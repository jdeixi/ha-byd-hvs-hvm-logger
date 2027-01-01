# Anleitung: HA BYD HVS/HVM Logger

Schritt für Schritt vom ersten Einrichten bis zum Alltag mit der Karte. Nachschlagen (alle Schlüssel, alle Optionen)
geht im [README](../README.de.md) und in der [Fronius-Anleitung](../fronius-gen24/README.md).

*English version: [guide.md](guide.md)*

<sub>Alle Bilder stammen aus der Simulation der Testseiten bzw. aus erfundenen Daten (keine echte Anlage), Home
Assistant im Dunkelmodus.</sub>

**Inhalt**

- [Was das Paket kann](#was-das-paket-kann)
- **Teil 1 – Einrichten:** [1. Voraussetzungen](#1-voraussetzungen) · [2. byd_hvs](#2-integration-byd_hvs-einrichten) ·
  [3. Karten installieren](#3-karten-installieren) · [4. Karte ins Dashboard](#4-karte-ins-dashboard) ·
  [5. Kennzahl-Sensoren](#5-kennzahl-sensoren) · [6. Warnung](#6-warnung-aufs-handy) ·
  [7. Ältere Daten und Archiv](#7-ältere-daten-und-tagesarchiv-optional) · [8. BMS-Log](#8-bms-ereignislog-optional) ·
  [9. Fronius GEN24](#9-fronius-gen24-optional) · [10. PV-Karten und Sprache](#10-pv-karten-und-sprache)
- **Teil 2 – Bedienen:** [Karte lesen](#die-karte-lesen) · [Detailansicht](#detailansicht-eines-moduls) ·
  [Tag abspielen](#tag-abspielen) · [Skala und Min/Max](#skala-und-minmax-je-zelle) · [Akku-Info](#akku-info) · [Modul nachrüsten](#modul-nachrüsten-oder-tauschen) · [Verlauf & Bericht](#verlauf--bericht) · [BMS-Log](#bms-log-ansehen) ·
  [Akku-Bilanz](#akku-bilanz) · [Alles in einer Ansicht](#alles-in-einer-ansicht-neu--klassisch) · [Handy](#am-handy) · [Akku-Steuerung](#akku-steuerung-fronius)
- **Teil 3:** [Nach jedem Update](#nach-jedem-update) · [Updates](#updates-karten-kommen-von-selbst-blueprints-und-helfer-nicht) ·
  [HA Container oder Core](#ha-container-oder-core-ohne-add-ons) · [Alles wieder entfernen](#alles-wieder-entfernen) ·
  [Wenn etwas nicht klappt](#wenn-etwas-nicht-klappt)

---

## Was das Paket kann

![Akku-Zellen-Karte](bilder/de/01-uebersicht.png)

- **Jede Zelle sehen:** alle Zellen aller Module und Türme (HVS und HVM, 1–3 Türme) als Balken. Die Farbe zeigt die
  Abweichung vom Median: grün normal, gelb ≥ 60 mV tiefer, rot ≥ 120 mV tiefer. So fällt eine schwächer werdende
  Zelle früh auf – am deutlichsten bei leerem Akku.
- **Kennzahlen:** Ladestand, Leistung, Spannung, Spreizung, tiefste/höchste Zelle, Temperatur, Gesundheit,
  Energie rein/raus, Wirkungsgrad; dazu Modulspannung und SOC je Modul. **Rein/raus** zeigt groß den Tag: heute, mit
  der Tag-Leiste den gewählten Tag (aus der Statistik von Home Assistant). Klein darunter steht „gesamt“: die Summe aus
  den Akku-Zählern der Energie-Einstellungen über die ganze Statistik (seit wann, steht in der Erklärung); daraus kommt auch
  der Wirkungsgrad. Stehen dort **mehrere Akkus**, gelten beide Kacheln für alle zusammen; ab Akku-Zellen 0.57.0 steht dann
  „2 Akkus zusammen“ darunter. Nur für diesen Akku: Karte bearbeiten → „Weitere Einstellungen“ → „Energiezähler dieses
  Akkus“ und dort seine zwei Energiezähler wählen (geladen und entladen). Das gilt dann auch für „Zyklen“ und die
  Zwangsnachladungen. Die Akku-Bilanz zählt ebenfalls alle Akkus zusammen, dort trägst du die Zähler als `battery:` in der
  YAML ein. Die BMU misst bei kleiner Last zu wenig Strom, ihre Zähler stehen in „Akku-Info“ (wie bisher mit
  `totals: bmu`). Ohne Akku in den Energie-Einstellungen nimmt die Karte ab 0.49.0 die Akku-Zähler aus den Optionen der
  Begleit-Integration (dieselben wie für die Kapazität); gibt es die auch nicht, kommt alles aus den Zählern der BMU –
  „gesamt“ ist dann die Summe über die ganze Laufzeit des Akkus („12.345“ sind 12 345 kWh). Gibt es zu den Zählern keine Statistik, steht nur
  die Summe da, mit „gesamt“ dahinter. Mit `energy_period: cycle` (ab Akku-Zellen 0.46.0; im Formular unter „Weitere“:
  „„rein / raus“ zählt“ → „je Zyklus“) zeigt die Kachel groß statt des Tages den **letzten abgeschlossenen Zyklus** –
  von Tiefpunkt zu Tiefpunkt, siehe [Verlauf & Bericht](#verlauf--bericht) → Zyklen –, klein den laufenden; beim Abspielen
  eines Tages weiter den Tag. Steht über die ganze Summe **mehr raus als rein**, zeigt „Wirkungsgrad“ „–“
  statt eines Werts über 100 % (ab Akku-Zellen 0.35.0): Lässt sich das Mehr damit erklären, dass der Akku beim Beginn
  der Statistik voll war (raus − 97 % von rein höchstens ein voller Akku), steht „noch zu wenig Daten“ – das gibt sich mit
  weiteren Ladungen. Sonst kann die Statistik nicht stimmen („Statistik prüfen“, Kachel gelb): Meist fehlt ein Stück der
  Langzeitstatistik oder ein Zähler wurde gewechselt. Die Erklärung steht im ⓘ und in „Akku-Info“ unter der Tabelle,
  dazu der Zählerstand der Sensoren, wenn sie länger zählen als die Statistik. Nachsehen unter Einstellungen → Werkzeuge → Statistik (ältere Versionen:
  Entwicklerwerkzeuge → Statistik). Ab Akku-Zellen 0.36.0 wird zusätzlich **jeder Monat** geprüft: Kam in einem Monat
  mehr heraus als hinein – um mehr als einen vollen Akku –, kann die Statistik dort nicht stimmen, auch wenn die Summe
  stimmig aussieht. Dann bleibt der Wert stehen, die Kachel wird gelb, und der Hinweis nennt diese Monate mit einem
  geschätzten Wirkungsgrad ohne sie.
- **Trend der schwächsten Zelle** über Wochen und Monate, **Detailansicht** je Modul mit 24-h-Verlauf,
  **Tag abspielen** wie ein Video mit Tagesgrafik, **Min/Max je Zelle** wie im BYD-Logger, **BMS-Ereignislog** in einem Fenster.
- **Verlauf & Bericht:** Module beim tiefsten Ladestand über Monate, Ausgleich je Modul, **nutzbare Kapazität**
  zwischen leer und voll, Firmware-Updates als Markierung – und ein Zustandsbericht für Installateur oder BYD.
- **Akku-Bilanz** (Knopf „Bilanz“ oder eigene Karte): was der Akku in Euro bringt, je Monat und Jahr; sein **Lebenslauf** mit Zyklen,
  Wirkungsgrad, nutzbarer Kapazität, SoH und **Zwangsnachladungen** aus dem Netz; und ob er **zur Anlage passt**.
- **Warnung** aufs Handy bei zu tiefer Zelle, zu großer Spreizung oder BMS-Fehler – und eine **Frühwarnung**, wenn
  ein Modul schwächer wird oder die nutzbare Kapazität sinkt.
- Optional für **Fronius GEN24**: Laden aus dem Netz mit Ziel und Endzeit, **Laden & Halten** (z. B. vor einer
  angekündigten Abschaltung), **Lade-Bremse** als Zellschutz und **Kalibrierhilfe** für die SOC-Kalibrierung des BMS.
- Drei **PV-Karten**: Statistik, MPPT-Heatmap, Sonnen-Vorschau.
- **Daten-Import:** alte Werte aus dem BYD-Logger und aus Fronius Solar.web übernehmen (Schritt 7).
- Alle Karten in 12 Sprachen (Neo 3 und der Daten-Import ab 1.75.0, davor auf Deutsch und Englisch).

| HVM mit 3 Türmen | Akku-Steuerung mit Laden & Halten, Lade-Bremse und Kalibrierhilfe |
|---|---|
| ![HVM 3 Türme](bilder/de/09-hvm-3-tuerme.png) | ![Akku-Steuerung](bilder/de/07-akku-steuerung.png) |

---

# Teil 1 – Einrichten

Pflicht sind nur die Schritte 1–4. Alles danach ist ein Baustein, den man dazunehmen kann.

**In drei Stufen** – nach jeder Stufe kann man aufhören, alles bis dahin läuft für sich:

| Stufe | Was man davon hat | Schritte |
|---|---|---|
| **1 · Anzeigen** | Akku-Zellen-Karte mit allen Zellen, Detailansicht, Akku-Info und Akku-Bilanz | 1–4 |
| **2 · Mehr Daten** | Trend, Warnung aufs Handy, ältere Tage abspielen, BMS-Log, Verlauf & Bericht | 5–8 |
| **3 · Steuern** | Akku-Steuerung für Fronius GEN24 Plus (Laden aus dem Netz, Laden & Halten, Schutz-Automatiken) | 9 |

> **↗ Ein-Klick-Links:** Ein Link mit ↗ springt direkt an die richtige Stelle im eigenen Home Assistant (über
> [my.home-assistant.io](https://my.home-assistant.io); beim ersten Mal fragt die Seite einmal nach der Adresse des
> eigenen Home Assistant). Der Weg von Hand steht immer daneben. Links zum Marketplace gehen ab Home Assistant 2026.11.

## 1. Voraussetzungen

- [ ] Home Assistant **2024.10 oder neuer** (HA OS, Supervised, Container oder Core – zu Container und Core siehe
      [HA Container oder Core](#ha-container-oder-core-ohne-add-ons))
- [ ] **Marketplace** (Einstellungen → Marketplace, seit Home Assistant 2026.11 eingebaut) – bei älteren Versionen **HACS**
- [ ] BYD Battery-Box Premium **HVS oder HVM**, die BMU ist im Heimnetz erreichbar (die Adresse, die auch
      BYD Be Connect benutzt; Port 8080)
- [ ] optional: Fronius **GEN24 Plus** mit der Community-Integration **fronius_modbus** (für die Akku-Steuerung; getestet mit 1.4.2, keine Beta nötig; im Marketplace unter „Fronius Modbus“)
- [ ] optional: das **Energie-Dashboard** von HA ist eingerichtet (für die PV-Karten)

## 2. Integration byd_hvs einrichten

Die Karten lesen die Werte der Community-Integration **byd_hvs** („BYD HVS/HVM/LVS Battery“).

> **Marketplace oder HACS?** Seit Home Assistant 2026.11 ist HACS eingebaut und heißt **Marketplace**. Diese Anleitung
> nimmt den neuen Namen. Bei älteren Versionen stattdessen HACS öffnen, „Herunterladen“ statt „Installieren“ wählen und
> Home Assistant nach dem Installieren einer Integration neu starten. Wer HACS schon nutzt: Das Update auf 2026.11
> übernimmt alles von selbst.

1. Einstellungen → Marketplace → Suche „BYD“ → den Eintrag von **bbr111** (`bbr111/byd_hvs`) öffnen → **Installieren**
   ([↗ im Marketplace öffnen](https://my.home-assistant.io/redirect/marketplace_repository/?owner=bbr111&repository=byd_hvs)).
2. Die Einrichtung öffnet sich meist gleich. Wenn nicht: Einstellungen → Geräte & Dienste → **Integration hinzufügen** →
   „BYD“ ([↗ Einrichtung starten](https://my.home-assistant.io/redirect/config_flow_start/?domain=byd_hvs)). Dort die Adresse der BMU eintragen.
3. In den **Optionen** der Integration (Zahnrad; [↗ byd_hvs öffnen](https://my.home-assistant.io/redirect/integration/?domain=byd_hvs)):
   - **Zelldaten pro Modul aggregieren** (`aggregate_modules`) **einschalten**. Ohne diese Option gibt es die Sensoren
     `sensor.byd_tower_1_module_1` … mit den Zellspannungen nicht – die Karte bleibt dann leer.
   - **Abfrageintervall** 30–60 s (Vorgabe 600 s; weniger als 10 s nimmt die Integration nicht an). Nur „Rückstand je
     Modul“ (experimentell, Schritt 6) lernt schneller, wenn „⏱ Abfrage“ in der Karte später auf **20 s** steht.
   - Einzelzell-Sensoren (eine Entität je Zelle) braucht die Karte nicht. Wer den Recorder schonen will, schaltet
     sie ab oder deaktiviert sie.
4. Den Sensor **„Tower 1 Balancing Status“** (je Turm einer) aktivieren: Einstellungen → Geräte & Dienste → BYD →
   Entitäten → Sensor anklicken → ⚙ → **Aktiviert**. Er ist ab Werk aus; ohne ihn zeigt die Karte
   „Ausgleich unbekannt“.
   - **Sensor nicht in der Liste?** Die allgemeine Liste (Reiter „Entitäten“) blendet deaktivierte aus. Klick stattdessen bei
     der Integration BYD auf „… Entitäten“, dort stehen alle. Oder nimm in der Liste unter **Filter → Status** den Haken bei
     „Aktiviert“ weg.

> **Wichtig:** Die BMU nimmt meist nur **eine** Verbindung an. Läuft daneben BYD Be Connect oder ein Logger am PC,
> kommen sich beide in die Quere – Werte fehlen zeitweise. Be Connect nach der Benutzung schließen.

## 3. Karten installieren

Eine einzige Datei lädt alle Karten des Pakets.

1. Einstellungen → Marketplace → Suche **„BYD HVS/HVM Logger“** (Typ Dashboard)
   ([↗ im Marketplace öffnen](https://my.home-assistant.io/redirect/marketplace_repository/?owner=jdeixi&repository=ha-byd-hvs-hvm-logger)).
2. **„HA BYD HVS/HVM Logger – Karten“** öffnen → **Installieren**. (Bis Paket 1.29.0 hieß der Eintrag ohne „– Karten“;
   der Marketplace zeigt den neuen Namen, sobald er das Paket neu eingelesen hat.)
3. Browser neu laden (in der Companion-App: Einstellungen → Companion App → Fehlerbehebung →
   *Frontend-Cache zurücksetzen*).

Die Ressource trägt der Marketplace selbst ein. Nachsehen muss man nur, wenn die Karte danach „custom element doesn't
exist“ meldet – siehe [Wenn etwas nicht klappt](#wenn-etwas-nicht-klappt).

**Begleit-Integration (empfohlen):** Für das Abfrageintervall in der Karte, das Tagesarchiv (Schritt 7) und das
BMS-Log-Fenster (Schritt 8) gibt es eine kleine Integration in einem eigenen Repository.

4. Einstellungen → Marketplace → Suche **„BYD HVS/HVM Logger“** → den Eintrag **„BYD HVS/HVM Logger –
   Begleit-Integration“** (Typ Integration) öffnen → **Installieren**
   ([↗ im Marketplace öffnen](https://my.home-assistant.io/redirect/marketplace_repository/?owner=jdeixi&repository=ha-byd-hvs-hvm-logger-integration)). Sie steht seit 14.12.2026 im Katalog;
   HACS vor 2026.11 findet sie genauso. Findet die Suche sie nicht (der Marketplace liest den Katalog erst nach einigen
   Stunden neu): Marketplace → **Über Link hinzufügen** → `https://github.com/jdeixi/ha-byd-hvs-hvm-logger-integration` → **Hinzufügen** → in der Liste
   öffnen → **Installieren** (verlangt einmal die Verbindung mit einem GitHub-Konto; HACS: ⋮ → **Benutzerdefinierte
   Repositories** → dieselbe Adresse, Typ **Integration**).
   Über den Marketplace braucht das erste Installieren keinen Neustart. Über HACS (vor 2026.11) danach
   **Home Assistant neu starten**, ebenso, wenn sie im nächsten Schritt nicht in der Liste erscheint.
5. Nach dem Installieren bietet der Marketplace **Einrichten** an. Oder von Hand: Einstellungen → Geräte & Dienste →
   **Integration hinzufügen** → „BYD HVS/HVM Logger“ ([↗ Einrichtung starten](https://my.home-assistant.io/redirect/config_flow_start/?domain=byd_hvs_logger)). Dann das Abfrageintervall
   wählen (z. B. 30 s; 0 = aus, dann gilt das Intervall von byd_hvs).
   **Im letzten Fenster („Benennen und zuordnen“) keinen Bereich wählen und den Gerätenamen lassen**, einfach auf
   „Überspringen und fertigstellen“. Sonst benennt Home Assistant die Sensoren um: Aus `sensor.byd_hvs_hvm_logger_…` wird zum
   Beispiel `sensor.keller_byd_hvs_hvm_logger_…`. Die Karten finden sie trotzdem, aber Entlade-Bremse, Ausgleichs-Halten,
   Wochenbericht und Frühwarnung schlagen die ursprünglichen Namen vor. Den Bereich kannst du danach in Ruhe am Gerät setzen;
   fragt Home Assistant dabei, ob es Entitäts-IDs neu erstellen soll, lehne ab. Dasselbe gilt beim Umzug auf 2.0
   („BYD HVS/HVM Manager“). Schon passiert? Siehe [Wenn etwas nicht klappt](#wenn-etwas-nicht-klappt).

Sie stößt byd_hvs im gewählten Abstand an, ohne dessen Einstellungen zu ändern, und gibt Archiv und BMS-Log nur mit
Anmeldung an die Karte.

Der Marketplace installiert nur die **Karten**. Die Kennzahl-Sensoren, das Tagesarchiv und das BMS-Log bringt die
Begleit-Integration mit. Helfer und die beiden Grund-Automationen der Akku-Steuerung legt die Karte an (ab Paket 1.33.0,
Schritt 9). Die übrigen Blueprints holt man mit den Links **↗ importieren**; von Hand kopiert wird nur ohne
Begleit-Integration (Sensoren, Skripte). Was bei einem Update von selbst mitkommt und was nicht, steht unter
[Updates](#updates-karten-kommen-von-selbst-blueprints-und-helfer-nicht).

## 4. Karte ins Dashboard

Dashboard → ✏ Bearbeiten → **Karte hinzufügen** → ganz unten **Manuell** → einfügen:

```yaml
type: custom:akku-zellen-card
```

Mehr braucht es nicht: Türme, Module, Zellen und Ausgleich erkennt die Karte selbst. Typisch ergänzt man später
beobachtete Zellen und den Trend (Schritt 5):

```yaml
type: custom:akku-zellen-card
title: Akku
watch: [15, "T2.M3.7"]        # Zelle 15 von Turm 1, Zelle 7 im Modul 3 von Turm 2
trend:
  entity: sensor.akku_schwachste_zelle_abweichung
  days: 90
```

**Ohne YAML (ab 1.43.0, Home Assistant ab 2024.11):** Karte anklicken → **Bearbeiten** zeigt ein Formular mit
Überschrift, beobachteten Zellen, Trend, Schwellen und Startwerten. Geschrieben wird nur, was man ändert. Sonderfälle wie
eine feste Skala als Liste bleiben YAML. Zeigt diese Anleitung YAML zum Eintragen (`control:`, `trend:`, `tabs` …), im
Fenster „Karte bearbeiten“ unten links auf **Code-Editor anzeigen**.

Tipp: Die Karte braucht Platz. In einer Ansicht vom Typ *Abschnitte* auf volle Breite stellen
(Karte → Layout → Breite), oder eine eigene Ansicht vom Typ *Panel* nehmen.

**Lieber gleich alles in einer Ansicht, ohne YAML?** Ab 1.31.0 gibt es das Dashboard **„BYD Akku“** zum Auswählen:
Einstellungen → Dashboards → Dashboard hinzufügen – siehe
[Alles in einer Ansicht](#alles-in-einer-ansicht-neu--klassisch).

Die **Akku-Bilanz** (siehe [Akku-Bilanz](#akku-bilanz)) braucht keine eigene Karte: Sie öffnet sich über den Knopf
**„Bilanz“** oben rechts in der Akku-Zellen-Karte, sobald das Paket geladen ist, und braucht nur den Akku in den
Energie-Einstellungen von HA. Wer sie lieber als eigene Karte im Dashboard hat:

```yaml
type: custom:akku-bilanz-card
```

## 5. Kennzahl-Sensoren

Vier Sensoren über alle Zellen: Spreizung, Abweichung der schwächsten Zelle (für den **Trend**), tiefste und
höchste Zellspannung (für Warnung und Lade-Bremse).

**Mit der Begleit-Integration ab 0.9.0 ist hier nichts zu tun.** Sie legt die vier Sensoren selbst an
(`sensor.akku_zellen_spreizung`, `sensor.akku_schwachste_zelle_abweichung`, `sensor.akku_tiefste_zellspannung`,
`sensor.akku_hochste_zellspannung`) – ohne Datei und ohne Neustart. Weiter mit Schritt 6.

**Ohne die Begleit-Integration** (oder mit einer älteren) gibt es zwei Wege:

- **Als Paket:** `helfer/byd_akku_zellen.yaml` nach `/config/packages/` kopieren. In `configuration.yaml` einmalig
  ```yaml
  homeassistant:
    packages: !include_dir_named packages
  ```
  Dann Entwicklerwerkzeuge → YAML → *Konfiguration prüfen* → Home Assistant neu starten.
- **Oder über die Oberfläche:** vier Template-Helfer nach `helfer/UI-Helfer.md` anlegen (Einstellungen → Geräte &
  Dienste → Helfer → Helfer erstellen → Template → Sensor; [↗ Helfer öffnen](https://my.home-assistant.io/redirect/helpers/)).

**Du hast die Sensoren schon** (Paket oder Template-Helfer) und aktualisierst die Integration auf 0.9.0? Dann bleibt
alles, wie es ist: Sie legt nichts doppelt an und fasst deine Sensoren nicht an. Umsteigen ist freiwillig – wie, steht
im [README der Integration](https://github.com/jdeixi/ha-byd-hvs-hvm-logger-integration#kennzahl-sensoren-ab-090). Nicht beides neu einbauen: Hat die Integration die Sensoren schon
angelegt, bekämen die aus dem Paket ein `_2` am Namen.

Der Trend füllt sich ab jetzt täglich. Wer Monate sofort sehen will: Schritt 7.

## 6. Warnung aufs Handy

1. Einstellungen → Automationen & Szenen → **Blueprints** → *Blueprint importieren* →
   `https://github.com/jdeixi/ha-byd-hvs-hvm-logger/blob/main/blueprints/automation/byd_akku_zellwarnung.yaml` ([↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fbyd_akku_zellwarnung.yaml))
2. Daraus eine Automation erstellen. Vorgaben: Zelle < 2,80 V (1 min), Spreizung > 350 mV (10 min), BMS-Fehler.
3. Für eine Push-Nachricht unter „Aktionen“ z. B. `notify.mobile_app_<handy>` mit `{{ title }}` und
   `{{ message }}` eintragen (Beispiel im README, Abschnitt 5). Ohne Aktion erscheint die Meldung in der
   Seitenleiste von HA.

**Frühwarnung** (braucht die Begleit-Integration ab 0.3.0 und das Tagesarchiv, Schritt 7): Blueprint
`https://github.com/jdeixi/ha-byd-hvs-hvm-logger/blob/main/blueprints/automation/byd_akku_fruehwarnung.yaml` ([↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fbyd_akku_fruehwarnung.yaml))
importieren und daraus eine Automation erstellen. Sie prüft einmal am Tag (Standard 09:00) und meldet höchstens alle
7 Tage:

- **Schwächstes Modul** (Sensor der Integration): tiefste Zelle des Moduls zum Turm-Median beim tiefsten Ladestand,
  Median der letzten 7 Tage, an denen der Ladestand bis 10 % fiel. Meldung unter −150 mV (gesunde Module: −5 bis
  −20 mV) oder wenn es in 30 Tagen um mehr als 40 mV schlechter wird.
- **SOC-Sprung unten** ab 10 Prozentpunkten im Schnitt der letzten fünf Male (aus dem BMS-Log, Schritt 8).
- **Nutzbare Kapazität** unter 70 % der Nennkapazität.

Gemeldet werden nur Werte der letzten 45 Tage (einstellbar). Jede Schwelle lässt sich ändern oder mit 0 abschalten. Die vorgegebenen Sensoren passen zu HA auf Deutsch; in anderen
Sprachen die drei Sensoren der Integration „BYD HVS/HVM Logger“ auswählen.

**Experimentell – Ausgleich je Modul** (Begleit-Integration ab 1.2.0, Paket ab 1.51.0): Der Sensor „Ausgleich
aufgeholt (experimentell)“ ist ab Werk deaktiviert. Wer ihn ausprobieren will: Einstellungen → Geräte & Dienste →
BYD HVS/HVM Logger → Entitäten → Sensor anklicken → ⚙ → **Aktivieren**. Nach etwa 30 Sekunden zeigt die
Karte Akku-Zellen in jedem Modulkasten eine Zeile „Ausgleich“ mit der Marke „exp.“ und dem Wert für 30 Tage
(z. B. „30 T +1,8 Ah“): gerechnet aus den Ausgleichsminuten im Tagesarchiv, keine Messung (README, Akku-Zellen). Wieder ausschalten: dort ⚙ → „Aktiviert“ aus → Aktualisieren.

**Experimentell – Rückstand je Modul** (Begleit-Integration ab 1.3.0, Paket ab 1.52.0): Auch der Sensor „Rückstand
je Modul (experimentell)“ ist ab Werk deaktiviert und wird genauso aktiviert. Ab dann lernt die Integration den
Widerstand jeder Zelle aus Stromsprüngen (stündlich, aus dem Recorder) und misst beim nächsten Laden durch etwa 60 %
mit höchstens 6 A. Die Ladung muss deutlich darunter beginnen, am besten unter 50 %, und so weit gehen, dass auch das leerste
Modul durch ist, also deutlich über 60 %. Im Modulkasten steht eine Zeile „Rückstand“ mit der Marke „exp.“: erst „lernt 47/100“, dann
„wartet“, nach einer Messung z. B. „1,0 Ah ±0,5“ (weniger Ladung als der Median der Module) oder „gleichauf“. Direkt
nach dem Einschalten steht etwa 3 Minuten „noch offen“, während des ersten Laufs „rechnet …“ (ab Paket 1.52.1,
„rechnet“ mit Begleit-Integration 1.3.1); „Fehler“ oder „keine Daten“ erklärt der Tooltip. Am Handy: Modul antippen,
im Modul-Fenster das ⓘ der Kachel „Rückstand“. Nur an einer HVS geprüft (README, Akku-Zellen). **Am
schnellsten lernt sie, wenn „⏱ Abfrage“ auf 20 s steht** ([siehe unten](#abfrage-für-rückstand-je-modul)).
Ab Begleit-Integration 1.4.0 und Paket 1.60.0 lernt sie dazu den **Dauerverlust** je Modul (verliert ein Modul jeden
Tag mehr als die übrigen?). Im Modul-Fenster steht in der Kachel „Rückstand“ erst „Dauerverlust: lernt, Messungen
über 6 von 21 Tagen“, frühestens nach 21 Tagen und 5 Messungen dann z. B. „Dauerverlust 35 mAh/Tag“ oder „kein Dauerverlust“. Fehlen nach
21 Tagen noch Messungen, zählt sie diese („lernt, 3/5 Messungen“, ab 1.61.0); ist das Ergebnis noch nicht eindeutig, steht
dort „noch unklar“. Einzustellen ist nichts.
Gezählt werden die Tage zwischen der ersten und der letzten Messung, nicht die Kalendertage: Ohne neue Messung bleibt die
Zahl stehen. Beginnt die Zählung neu, z. B. nach einem Update, bringt erst die zweite Messung wieder Tage dazu. Wann
zuletzt gemessen wurde, steht im ⓘ der Kachel (ab Paket 1.79.5).

### Abfrage für „Rückstand je Modul“

**Am besten „⏱ Abfrage“ (unten in der Karte, nur Admins) auf 20 s stellen.** Gelernt wird aus Stromsprüngen zwischen zwei
Abfragen. Je öfter abgefragt wird, desto mehr davon sieht die Integration:

| Werte kommen | lernt |
|---|---|
| alle 20 s | am schnellsten |
| alle 30 s | etwas langsamer |
| alle 60 s | etwa halb so schnell |
| seltener als alle 80 s | **nicht** – die Karte zeigt „Abfrage zu selten“ |

**30 bis 60 s gehen erst ab Begleit-Integration 1.5.0.** Bis 1.4.1 durften zwei Abfragen höchstens 25 s auseinanderliegen; mit 30 s
blieb die Zeile bei „lernt 0/100“. Nach dem Update holt die Integration die letzten Tage aus der HA-Datenbank nach.

Auch 2 oder 3 Türme HVS mit je 5 Modulen können jetzt lernen (an einer echten Anlage nicht geprüft). Ihr Auslesen dauert länger, die Werte kommen nur etwa alle 28 bzw. 37 s
(gerechnet aus den Wartezeiten von byd_hvs 0.5.1, gemessen ist nur ein Turm). Der Strom verteilt sich auf die Türme, darum sind
Sprünge ab 2 A je Turm seltener und das Lernen dauert länger.

Wie gut die Messung mit seltenerer Abfrage ist, wurde an den Aufzeichnungen einer HVS über zehn Monate nachgerechnet: Bei 60 s lagen
95 % der Werte weniger als 0,2 Ah neben denen mit 20 s; einzelne weichen stärker ab. Die Karte zeigt eine Spanne von etwa ±0,5 Ah an. An HVM ist das nicht geprüft.

## 7. Ältere Daten und Tagesarchiv (optional)

- **„Tag abspielen“ für mehr als 10 Tage:** Der HA-Verlauf hält meist nur 10 Tage. Das Tagesarchiv sichert jede Nacht
  den Vortag nach `/config/byd_hvs_logger/archiv/` und rechnet dabei auch Ausgleich, Energie und die
  Kapazitäts-Messungen für „Verlauf & Bericht“ und die Frühwarnung. Die Karte bekommt das Archiv über die
  Begleit-Integration (Schritt 3).
  - **Mit der Begleit-Integration ab 0.4.0** schreibt sie das Archiv selbst – nichts weiter einzubauen. Prüfen:
    Einstellungen → Geräte & Dienste → BYD HVS/HVM Logger → **Konfigurieren** → „Tagesarchiv schreiben durch“ =
    **Integration**. Der Knopf „Tagesarchiv jetzt schreiben“ holt fehlende Tage der letzten 9 Tage sofort; der Sensor
    „Tagesarchiv“ zeigt den neuesten Tag (sollte gestern sein). Nachholen geht nur für Tage, die noch in der
    HA-Datenbank stehen: Bei kurzer Aufbewahrung (`recorder: purge_keep_days`, Standard 10) sind es entsprechend weniger.
    Ab 1.0.0 liest die Integration über den Recorder von HA und geht so mit jeder Datenbank (SQLite, MariaDB/MySQL,
    PostgreSQL); vorher und mit dem Skript nur mit der Standard-Datenbank SQLite.
  - **Als Skript** (ohne Begleit-Integration oder mit „… durch: Skript“): Einbau in `archiv/akku_archiv_paket.yaml`
    beschrieben (Skript nach `/config/scripts/`, Paketdatei nach `/config/packages/`, Neustart). Beim Aktualisieren
    einfach die Dateien ersetzen.
  - **Umstieg vom Skript:** Option auf „Integration“ stellen, dann `/config/scripts/akku_archiv.py` und
    `/config/packages/akku_archiv.yaml` entfernen und HA neu starten. Eine `akku_archiv.yaml` bis Paket 1.8.0 würde
    sonst um 00:20 zusätzlich schreiben.
  - **Akku-Energie vom Wechselrichter (empfohlen, ab Begleit-Integration 0.5.0):** Das BMS kann bei kleiner Last zu
    wenig Strom messen (gemessen an einer HVS 12,8: übers Jahr ~7 % der Energie). In derselben Einstellung „Akku geladen – Energiezähler“ und „Akku
    entladen – Energiezähler“ wählen. Bei Fronius sind das „Speicher-Ladeenergie gesamt“ und „Speicher-Entladeenergie gesamt“
    von fronius_modbus (mit der Integration „SunSpec“ gehen auch `…_mppt_module_2_lifetime_energy` und
    `…_mppt_module_3_lifetime_energy`). Beim Speichern prüft die Integration die Zähler; danach rechnet sie alle
    Archivtage einmal neu (Sekunden). In „Verlauf & Bericht“ → Kapazität steht dann „Energie aus den Akku-Zählern des
    Wechselrichters“ und um wie viel das BMS darunter lag.
  - **Tageslogs im Format des BYD-Loggers (optional, ab Begleit-Integration 0.7.0; HVS mit 1–3 Türmen, mehrere ab
    0.10.0 – mit 2 Türmen an einer echten Anlage gelaufen, 3 Türme noch nicht):** Das Tagesarchiv hat alle
    2 Minuten einen Wert, ohne Strom, Zählerstände und einzelne Temperaturen. Wer jede Abfrage (etwa alle 20 s)
    aufheben will, tippt in derselben Einstellung unter „Tageslogs – Ordner“ den vollständigen Pfad eines Ordners ein,
    den es schon gibt. Mit Home Assistant OS ist das am besten eine eingebundene Freigabe (Einstellungen → System →
    Speicher → Netzwerkspeicher hinzufügen, Verwendung „Freigabe“ → `/share/<Name>`). Mit Home Assistant Container
    (Docker) gibt es diesen Menüpunkt nicht: die Freigabe am Rechner einhängen, den Ordner dem Container als Volume
    geben (z. B. `/mnt/nas/akkulogs:/media/akkulogs`) und einen Unterordner aus Sicht des Containers eintragen (z. B.
    `/media/akkulogs/byd`). Dann schreibt der Nachtlauf je Tag vier Dateien: `JJJJMMTT_BATT.log`,
    `…_BYD_BMS1.log` und `…_BYD_BMS1_SEC.log`, aufgebaut wie die Tageslogs des BYD-Loggers (er lädt sie über
    „Logdatei laden“ → `JJJJMMTT_BATT.log`), dazu `…_BYD_BMS1_HA.log`
    mit jedem Temperaturfühler, SOH und Zustand. Rund 6 MB je Tag. Gleich nach dem Speichern kommen die letzten
    9 Tage. Der Knopf „Tageslogs von heute schreiben“ schreibt den laufenden Tag bis jetzt. Dateien, die nicht von der
    Integration stammen, überschreibt sie nie. Einzelheiten stehen im README, Schritt 7.

### Alte Daten übernehmen (BYD-Logger, Solar.web)

Mit der Karte **Daten-Import** reichen Trend, Statistik und Energie-Dashboard auch in die Zeit vor Home Assistant zurück.
Sie übernimmt Tageslogs des „BYD-Logger mit Ladeleistungsbegrenzung“ und Excel-Exporte aus **Fronius Solar.web Premium**.

![Daten-Import](bilder/de/28-daten-import.png)

1. **Karte einbauen:** Dashboard → Karte hinzufügen → *Manuell* → `type: custom:daten-import-card`. Nach dem Import kannst
   du sie wieder entfernen. Zum Rückgängigmachen baust du sie einfach wieder ein.
2. **Dateien holen:**
   - BYD-Logger: der Ordner mit Dateien wie `20260125_BYD_BMS1.log`.
   - Solar.web: einen Bericht mit **allen Kanälen** und **5-Minuten-Werten** als Excel exportieren, je Jahr eine Datei.
3. **Auswählen:** oben „BYD-Logger“ oder „Solar.web“ antippen, dann den Ordner oder die Dateien wählen. Die Dateien bleiben
   auf deinem Gerät.
4. **Vorschau prüfen:** Je Sensor steht da, wie viele Stunden neu sind. „Gegenprobe passt“ heißt: In den Stunden, die es in der
   Datei und in Home Assistant gibt, stimmen die Werte überein. Bei Solar.web kannst du die Jahressummen mit dem Portal
   vergleichen und die Spalte je Zähler ändern.
5. **Übernehmen:** Der Browser lädt zuerst eine Sicherung herunter, dann werden die fehlenden Stunden geschrieben. Werte, die
   Home Assistant selbst aufgezeichnet hat, bleiben unverändert.
6. **Rückgängig machen:** unter „Frühere Importe“ auf der Karte.

Zum Übernehmen braucht es ein Administrator-Konto, einen Browser am PC (nicht die App; am Handy und in der App sagt die Karte das ab 1.36.0 oben) und Home Assistant 2026.11 oder neuer. Wer beide Quellen hat, übernimmt
zuerst den BYD-Logger. Für das Tagesarchiv braucht es die Begleit-Integration ab 0.6.0. Kosten in Euro werden nicht
nachgetragen.

## 8. BMS-Ereignislog (optional)

Das BMS führt ein eigenes Ereignislog (Laden/Entladen, Zellausgleich, SOC-Kalibrierungen, Uhr stellen, Fehler).
Nur dort sieht man zum Beispiel, **ob das BMS seinen Ladestand kalibriert hat**.

**Mit der Begleit-Integration ab Version 0.2.0** (Schritt 3) ist nichts weiter zu tun: Sie liest das Log selbst aus dem
Akku (die Adresse schlägt sie aus byd_hvs vor; ab 0.9.0 steht sie in ihren eigenen Einstellungen), standardmäßig alle 3 Stunden, und liefert den Sensor **„BMS letzte Kalibrierung“**. In der
Akku-Zellen-Karte erscheint oben rechts der Knopf **„BMS-Log“**. Wer bisher den Paketteil (Skript) benutzt hat: in den
Optionen der Integration „BMS-Log lesen durch“ auf **„Integration“** stellen – die Datenbank wird weiterverwendet.
Solange der Paketteil noch eingebaut ist, beim Aktualisieren auch `/config/scripts/byd_bmslog.py` ersetzen: Sein
Sensor schreibt die Ereignisliste stündlich neu – mit einem alten Skript fehlen dann die Sprünge an den Enden.

**Ohne Begleit-Integration** (oder mit „BMS-Log lesen durch: Skript“):

1. `bmslog/byd_bmslog.py` nach `/config/scripts/byd_bmslog.py` kopieren.
2. `bmslog/bmslog_paket.yaml` nach `/config/packages/byd_bmslog.yaml` kopieren und darin `AKKU-ADRESSE` durch die
   Adresse der BMU ersetzen (dieselbe wie in byd_hvs).
3. Konfiguration prüfen, Home Assistant neu starten.

Danach liest HA jeden Abend um 20:00 bis zu 500 neue Einträge (in Häppchen, damit byd_hvs weiter abfragen kann),
der Sensor `sensor.akku_letzte_kalibrierung_bms` zeigt die letzte Kalibrierung und – mit der Begleit-Integration
(Schritt 3) – erscheint in der Akku-Zellen-Karte oben rechts der Knopf **„BMS-Log“**. Die Ereignisliste liegt in
`/config/byd_hvs_logger/bmslog/` und geht nur mit Anmeldung an die Karte.

## 9. Fronius GEN24 (optional)

Nur für **Symo/Primo GEN24 Plus** (Verto Plus: von fronius_modbus unterstützt, mit diesem Paket ungeprüft) mit der
Community-Integration **Fronius Modbus** (`fronius_modbus`; nicht die eingebaute „Fronius“, sie reicht dafür nicht – unter
Einstellungen → Geräte & Dienste prüfen) und Modbus TCP am Wechselrichter
an, Steuerung erlaubt.
Ausführlich in der [Fronius-Anleitung](../fronius-gen24/README.md). Noch die alte „Fronius Modbus“ von redpomodoro? Nicht
löschen, sondern [umsteigen](../fronius-gen24/README.md#umstieg-von-redpomodoro).

1. **Helfer:** Ab Akku-Steuerung 0.28.0 legt die Karte sie an: zuerst die Karte aufs Dashboard (Punkt 4), dann als
   Admin **„Helfer des Pakets fehlen“ → Ansehen → Anlegen** – ohne Datei und ohne Neustart
   ([Helfer anlegen in der Karte](#helfer-anlegen-in-der-karte)). Oder wie bisher:
   `fronius-gen24/akku_steuerung_helfer.yaml` nach `/config/packages/` → prüfen → neu starten. Bei **einem** Weg bleiben.
2. **Blueprints importieren** (wie in Schritt 6, oder direkt mit **↗ importieren**), je nach Wunsch. Die beiden
   Grundlagen – **Akku-Steuerung** und **Laden & Halten** – kann ab Akku-Steuerung 0.30.0 die Karte anlegen, samt
   Automation: Karte aufs Dashboard (Punkt 4), Helfer anlegen (Punkt 1), dann als Admin
   **„Einrichtung: Die Automation fehlt für …“ → Ansehen** ([Einrichtung in der Karte](#einrichtung-in-der-karte)).
   Für diese beiden entfallen dann dieser und der nächste Punkt – ab Akku-Steuerung 0.41.0 (Paket 1.53.0) auch für
   die **Lade-Grenze**. Wer die Dateien
   schon von Hand kopiert hat, bleibt dabei – sonst gibt es den Blueprint zweimal (siehe
   [Updates](#updates-karten-kommen-von-selbst-blueprints-und-helfer-nicht)):
   - `fronius_akku_steuerung.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_steuerung.yaml) – Laden aus dem Netz mit Leistung, Ziel und Endzeit (**Grundlage für alles**)
   - `fronius_akku_laden_halten.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_laden_halten.yaml) – Laden & Halten
   - `fronius_akku_lade_bremse.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_lade_bremse.yaml) – Lade-Bremse (braucht den Sensor „höchste Zellspannung“ aus Schritt 5)
   - `fronius_akku_lade_grenze.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_lade_grenze.yaml) – Lade-Grenze, ab 1.53.0: höchste
     Ladeleistung des Akkus beim Laden aus PV (Speicher-Steuermodus und PV-Ladebegrenzung wie bei der Lade-Bremse
     eintragen; steht nach dem Anlegen auf „Aus“; ab Paket 1.53.0 legt sie auch die Karte an)
   - `fronius_akku_kalibrierhilfe.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_kalibrierhilfe.yaml) – Kalibrierhilfe
   - `fronius_akku_ladesperre.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_ladesperre.yaml) – Ladesperre für „Modul nachrüsten“ (braucht Laden & Halten)
   - `fronius_akku_vollladen.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_vollladen.yaml) – Vollladen-Wächter (Leistungs-Helfer der Akku-Steuerung eintragen)
   - `fronius_akku_entlade_bremse.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_entlade_bremse.yaml) – Entlade-Bremse (Notstromreserve wie bei Laden & Halten eintragen)
   - `fronius_akku_netzladen_sanft.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_netzladen_sanft.yaml) – Sanftes Netzladen (Speicher-Steuermodus, Netz-Ladeleistung und
     Leistungs-Helfer wie bei der Akku-Steuerung eintragen)
   - `akku_reserve_nachfuehren.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fakku_reserve_nachfuehren.yaml) – Reserve nachführen (Notstromreserve und den Ladestand des Wechselrichters wie bei Laden & Halten eintragen; den
     Startwert danach in der Karte einstellen, nach dem Anlegen steht er auf 5 %)
   - `fronius_akku_zeitplan.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_zeitplan.yaml) – Zeitplan: Laden & Halten zu festen Uhrzeiten (braucht Laden & Halten; Notstromreserve wie
     dort eintragen, die Zeiten danach in der Karte einstellen)
   - `fronius_akku_lastspitzen.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_lastspitzen.yaml) – Lastspitzen: höchste Viertelstunde im Monat anzeigen und Netzladen begrenzen (Zähler
     für den Netzbezug, Netzleistung und Leistungs-Helfer der Akku-Steuerung eintragen)
   - `fronius_akku_netzziel.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_netzziel.yaml) – Spitzen kappen und Einspeisen (braucht fronius_modbus mit Web-Zugang)
   - `fronius_akku_spitzen_modbus.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_spitzen_modbus.yaml) – experimentell: Spitzen kappen ohne Web-Zugang (Netzleistung, Speicher-Steuermodus und
     Entladebegrenzung eintragen; vorher die [Beschreibung](../fronius-gen24/README.md) unter „Lastspitzen“ lesen)
   - `fronius_akku_winter_schonung.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_winter_schonung.yaml) – Winter-Schonung: Liegt der Akku fast leer und die tiefste Zelle viele Stunden unter der
     Schwelle, startet sie Laden & Halten (braucht Laden & Halten; Notstromreserve wie dort eintragen; steht nach dem Anlegen auf „Aus“)
   - `fronius_akku_ausgleich.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Ffronius_akku_ausgleich.yaml) – Ausgleichs-Halten: fährt einen Turm mit einem
     hinkenden Modul einmal über Laden & Halten in ein Fenster, in dem das BMS ausgleicht (braucht Laden & Halten;
     Notstromreserve wie dort eintragen; steht nach dem Anlegen auf „Aus“)
   - `akku_wochenbericht.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fakku_wochenbericht.yaml) – Wochenbericht: einmal pro Woche eine Meldung, was die Automatiken getan haben (Meldung und, falls
     vorhanden, einen Preis-Sensor eintragen; nicht nur für Fronius)
   - `akku_knoepfe.yaml` [↗ importieren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fjdeixi%2Fha-byd-hvs-hvm-logger%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fakku_knoepfe.yaml) – Knöpfe in Meldungen: führt „Heute nicht“ (Vollladen) und „Jetzt beenden“ (Laden & Halten) in
     Push-Meldungen der App aus (die Personen eintragen, die sie benutzen dürfen)
3. Aus jedem Blueprint eine Automation erstellen. Pflicht sind nur die Entitäten von fronius_modbus
   (Speicher-Steuermodus, Netz-Ladeleistung …; bei Laden & Halten die Zahl **„Notstromreserve“** und – empfohlen –
   denselben Speicher-Steuermodus). Der Rest passt zu den Helfern.
4. **Karte:** Dashboard → Karte hinzufügen → „Akku-Steuerung“ suchen. Ab Karte 0.18.1 stehen die Zeilen unten schon drin
   (die Lade-Bremse, wenn ihr Helfer existiert – ab 0.28.0 auch, wenn es noch gar keine Helfer gibt), dazu
   `compact: true`: Die Regler erscheinen dann nach „Laden aus Netz“. Fehlen die Helfer (Schritt 1), sagt die Karte das
   ab 0.25.0 oben in einem gelben Kasten, nennt sie und verlinkt die Fronius-Anleitung (Einbau); ab 0.28.0 bietet sie
   Admins gleich darunter an, sie anzulegen. Ab 1.43.0 stellt man Ansicht, Nennkapazität und die sichtbaren Teile auch
   im Formular unter „Karte bearbeiten“ ein (Bild unter der Liste). Sonst „Manuell“ und einfügen:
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
5. **Lade-Bremse, Lade-Grenze, Sanftes Netzladen, Kalibrierhilfe, Entlade-Bremse, Reserve nachführen, Zeitplan, Lastspitzen und Einspeisen zuerst auf „Beobachten“** stellen und ein paar Tage im Logbuch ansehen, was sie
   tun würden. Erst dann „Aktiv“. In neueren Home Assistant heißt das Logbuch in der Seitenleiste **„Aktivität“**; die Karte nennt ab 0.64.0
   den Namen, der bei dir gilt.
6. **Laden & Halten vor dem Ernstfall testen** – die drei Tests stehen in der Fronius-Anleitung (Halten ohne Laden,
   Laden und Halten, Stromausfall). Voraussetzung ist eingerichteter **Notstrom** am Wechselrichter und
   fronius_modbus **mit Web-Zugang** (nur dann gibt es die Notstromreserve).

<img src="bilder/de/40-kartenformular.png" width="360" alt="„Karte bearbeiten“ der Akku-Steuerung: Ansicht, Sprache, Nennkapazität, Nur Admins, Teile">

## 10. PV-Karten und Sprache

- **PV-Karten** brauchen keinen BYD-Akku, nur das Energie-Dashboard:
  `type: custom:pv-statistik-card`, `custom:mppt-heatmap-card`, `custom:sonnen-vorschau-card` – Einzelheiten in
  [pv-karten.md](pv-karten.md).
- **Preise** in Statistik und Heatmap: bei mehreren Netz-Zählern (z. B. Hoch-/Niedertarif, EDF Tempo) oder einem
  Bezugspreis-Sensor ohne `tarife` (z. B. Tibber, Nordpool) der Bezugspreis jeder Stunde, wie in der Akku-Bilanz
  (siehe unten); sonst der Tarif des Tages. Ein wechselnder Einspeisepreis (z. B. Börsenpreis) gilt ab 1.80.0 ebenso je Stunde
  ([wie genau](pv-karten.md#pv-statistik-custompv-statistik-card)). Preis-Sensoren in ct/kWh oder EUR/MWh
  rechnen die Karten um (Einspeisung ab 1.79.2, Bezug ab 1.79.3). Am besten ist trotzdem ein Sensor in €/kWh ([warum](pv-karten.md#pv-statistik-custompv-statistik-card)). Die Stundenpreise lädt die Karte im Hintergrund nach (bis dahin fehlen die
  Euro-Werte); in den klassischen Karten sagt ein Hinweis unter der Grafik, woher der Preis kommt. Ersparnis = was der
  Strom des Hauses ohne Anlage gekostet hätte − was der Netzbezug kostet: Strom, der aus dem Netz in den Akku geht,
  zählt als Netzbezug, nicht als Ersparnis (ab 1.27.1 auch in der Tagesansicht der neuen Ansicht, wie bei den Balken;
  ab 1.29.0 auch in Summe und Tagessumme der Heatmap – ihre Felder zeigen weiter jede Stunde für sich).
- **Autarkie** („vom Verbrauch selbst gedeckt“) = (Verbrauch − Netzbezug) ÷ Verbrauch, nie unter 0 – ab 1.73.0 auch in der
  Tagesansicht der neuen Ansicht. Lädt der Akku aus dem Netz, sinkt sie an diesem Tag deutlich, und die Tagesansicht nennt die Menge
  („… kWh gingen aus dem Netz in den Akku“). Verbraucht das Haus den Strom erst am nächsten Tag, steigt sie dort.
- **Neue Ansicht:** `type: custom:reiter-neo-card` zeigt alles in einer Karte – siehe
  [Alles in einer Ansicht](#alles-in-einer-ansicht-neu--klassisch).
- **Sprache:** Die Karten nehmen die Sprache von Home Assistant (Profil → Sprache). Fest einstellen je Karte mit
  `language: en` (oder `de`, `it`, `fr`, `es`, `pt`, `cs`, `pl`, `sl`, `hr`, `sk`, `nl`).
- **Uhrzeit:** Akku-Zellen und Akku-Steuerung zeigen Uhrzeiten ab 1.74.0 mit 12 oder 24 Stunden, wie in deinem Profil unter
  „Uhrzeitformat“ eingestellt. Eingetippt wird immer mit 24 Stunden.

---

# Teil 2 – Bedienen

## Die Karte lesen

![Übersicht](bilder/de/01-uebersicht.png)

- **Balken** = Spannung einer Zelle. **Farbe** = Abstand zum Median aller Zellen: grün normal, gelb ≥ 60 mV tiefer,
  rot ≥ 120 mV tiefer, blau ≥ 60 mV höher. Die gestrichelte Linie ist der Median.
- **Zellnamen:** `M1.15` = Modul 1, Zelle 15; bei mehreren Türmen `T2.M1.15`.
- **Turm-Kopf** (bei mehreren Türmen): Ladestand des Turms vom BMS, **Spannung am Link** (Ausgang des Turms zum
  Wechselrichter, ab 1.40.0), Ø und Spreizung. Hat ein Turm fast keine Spannung am Link (unter 50 V), ein anderer aber
  schon, steht dort gelb **„getrennt“**: Der Turm hat sich vom Bus abgekoppelt (etwa weil er voll ist) und lädt und
  entlädt gerade nicht. Mit nur einem Turm steht das nie da – dort hat der Link auch bei leerem Akku in Ruhe 0 V.
  Ob ein Turm laden darf, meldet byd_hvs nicht; das zeigt die Karte darum nicht.
- **Modulkopf:** Durchschnitt und Abstand zum Median, darunter **Modulspannung** (Summe der Zellen) und **SOC vom
  BMS**. Ein „≈ %“ dahinter ist ein geschätzter Modul-SOC – nur in Ruhe und nur unter 10 % bzw. über 95 %, denn
  dazwischen ist die Ruhespannung von LFP zu flach.
- **Ausgleich:** Zellen, die das BMS gerade ausgleicht, bekommen einen Punkt oder einen Streifen (Umschalter
  „Punkte/Balken“ unten).
- **Beobachtet:** die Zellen aus `watch` mit Spannung und Abstand zum Median.
- **Trend:** Tagesminimum der schwächsten Zelle (mV unter dem Median). Gelbe und rote Punkte = Tage über den
  Warnschwellen. Einen Punkt antippen öffnet diesen Tag zum Abspielen.
- **Tipp:** Schwache Zellen zeigen sich vor allem bei **leerem Akku** (unter ~10 %). Bei vollem Akku sehen alle
  Zellen fast gleich aus.

## Detailansicht eines Moduls

Ein Modul antippen öffnet die Detailansicht:

![Detailansicht](bilder/de/02-detailansicht.png)

- oben die Kennzahlen des Moduls, darunter große Zellbalken mit Spannungsachse. „SOC geschätzt“ hat nur in Ruhe einen
  Wert; sonst steht dort gekürzt der Grund (ganzer Text beim Überfahren oder Antippen).
- **Verlauf 24 h:** Band aller Zellen (grau), beobachtete bzw. schwächste Zelle (rot), Median, Ladestand (Fläche)
- **Tag-Leiste** über dem Verlauf (ab Akku-Zellen 0.24.0): „Letzte 24 h“ (live), Heute, Gestern, die Tage davor und 📅
  (Kalender aller Tage im Archiv) – wie bei „Tag abspielen“, nur direkt im Fenster. Ein Tag zeigt Verlauf, Balken und
  Kennzahlen dieses Tages, ‹ › blättert, ▶ spielt ihn ab. „Letzte 24 h“ oder „Live“ kehrt zurück. Es ist dieselbe
  Wiedergabe wie in der Karte: nach dem Schließen zeigt die Karte den gewählten Tag weiter.
- **Schieber** oder in den Verlauf tippen = Zeitpunkt wählen; Balken, Raster und Kennzahlen folgen. „Jetzt“ springt
  zurück.
- Eine **Zelle antippen** hebt sie im Verlauf hervor und zeigt Tiefst- und Höchstwert.
- ‹ › bzw. Pfeiltasten wechseln das Modul. Am Handy füllt die Ansicht den Bildschirm; ✕ schließt.

## Tag abspielen

![Tag abspielen](bilder/de/03-tag-abspielen.png)

1. Oben **„▶ Tag abspielen“** oder einen Tag wählen (Heute, Gestern, Wochentage, 📅 Kalender).
2. ▶ spielt den Tag ab (Tempo 30 s, 1 min oder 3 min pro Tag), ‹ › gehen in Schritten, der Schieber springt.
3. Unter dem Schieber zeigt die **Tagesgrafik** den ganzen Tag (0–24 Uhr) wie im BYD-Logger: **Leistung** als rote
   Balken (linke Achse in W, − = Laden), **Ladestand** als grüne Linie (rechte Achse, 0–100 %), **türkise Balken**
   am unteren Rand, wenn Zellen ausgeglichen werden. Die senkrechte Linie ist der gezeigte Zeitpunkt – Antippen oder
   Ziehen in der Grafik springt dorthin. **Rot hinterlegt** sind Nachladungen bis zur Reserve – der Wechselrichter
   hat den fast leeren Akku aus dem Netz nachgeladen (Zwangsnachladung). Bei mehreren Türmen kommt je Turm eine
   **gestrichelte Linie** dazu (Ladestand des Turms, ab 1.40.0); dann zeigen auch Turm-Kopf und Module den Ladestand und
   die Link-Spannung des Turms zum gewählten Zeitpunkt. Für Tage im HA-Verlauf (etwa 10 Tage) geht das immer; ältere
   Tage aus dem Tagesarchiv haben die Werte je Turm ab Begleit-Integration 1.1.0 bzw. Paket 1.41.0 (Archiv-Skript und
   Daten-Import) – für Tage, die danach geschrieben oder importiert werden. Schon archivierte Tage bleiben, wie sie sind.
   Bei Tagen aus BYD-Logger-Dateien ist die durchgehende Ladestand-Linie ab Paket 1.43.1 der ganze Akku (Mittel der
   Türme nach Modulzahl), vorher war es Turm 1; ab 1.43.2 sind auch tiefste und höchste Temperatur die aller Türme (die
   Akkuspannung bleibt die von Turm 1). Alte Tage rechnet die Karte Daten-Import neu, wenn man den Import dort
   „Rückgängig machen“ und neu importiert.
4. Karte, Kennzahlen, Trend-Markierung und Detailansicht zeigen den gewählten Zeitpunkt. **Live** beendet die
   Wiedergabe.

Ohne Tagesarchiv (Schritt 7) reicht das so weit zurück, wie der HA-Verlauf Daten hat (meist 10 Tage). Im Kalender
sind Tage mit Daten farbig – nach der größten Spreizung des Tages.

## Skala und Min/Max je Zelle

Der Knopf **„⇕ Skala“** unten öffnet die Einstellungen der Balken:

![Skala und Min/Max](bilder/de/04-min-max-skala.png)

- **Skala:** *Auto* zeigt kleinste Unterschiede (springt mit den Werten), *Tag* bleibt beim Abspielen fest,
  *3,00–3,50 V* und *2,70–3,75 V* zeigen, wo der Akku absolut steht, *Eigene* mit Doppelschieber. Bei fester Skala
  stehen oben und unten an den Balken die Grenzen der Skala in Volt (z. B. „3,50 V“ / „3,00 V“) – das sind keine
  Zellwerte.
- **Min/Max je Zelle** wie im BYD-Logger: *Heute*, *24 h* oder *Seit Zurücksetzen*. Jeder Balken ist dann **rot bis
  zum Tiefstwert, gelb bis zum aktuellen Wert, grün bis zum Höchstwert** im Zeitraum. Beim Abspielen gilt der ganze
  Tag.
- **Tiefstwert / jetzt / Höchstwert einzeln schalten** (ab Akku-Zellen 0.50.0): Die drei Felder unten (in der Karte und
  im Modul-Fenster) sind Knöpfe – antippen blendet den Wert aus oder ein, einer bleibt immer an. So lässt sich genauer
  hinsehen:
  - **ein Wert allein** – der Balken zeigt genau diesen (im Modul-Fenster auch die Zahl darüber); nur *jetzt* ist die
    normale Ansicht mit den Farben für die Abweichung, Tiefst- und Höchstwert stehen dann nur im Tooltip;
  - **Tiefstwert + Höchstwert** – die Spanne: der Balken schwebt vom Tiefst- zum Höchstwert (rote bzw. grüne Kante), ein
    gelber Strich zeigt den jetzigen Wert;
  - **Tiefstwert + jetzt** bzw. **jetzt + Höchstwert** – gestapelt wie mit allen dreien, nur ohne den fehlenden Teil;
  - **Skala „Auto“** reicht dann nur über die eingeschalteten Werte – mit nur Tiefstwert werden so wenige mV Unterschied
    zwischen den Zellen sichtbar. Liegt der Median außerhalb, fehlt seine Linie. Feste Skalen bleiben fest.
  - Beim Abspielen gelten Tiefst- und Höchstwert für den ganzen Tag – mit nur Tiefstwert oder nur Höchstwert stehen die
    Balken beim Ziehen also still.
- Alles merkt sich **jedes Gerät** für sich (Skala, Zeitraum und welche der drei Werte an sind). Als Vorgabe für alle:
  `minmax: today` bzw. `scale: …` in der Karten-Konfiguration.

Min/Max gilt auch in der Detailansicht:

![Min/Max in der Detailansicht](bilder/de/05-detail-min-max.png)

## Akku-Info

![Akku-Info](bilder/de/11-akku-info.png)

Knopf **„Akku-Info“** oben rechts: alle Werte des Akkus in einer Tabelle wie die BMS-Ansicht des BYD-Loggers –
Seriennummer, Typ, SOC, SOH, Spannung intern/Link, Strom, Leistung, Umin/Umax mit Zelle, Uav/Udiff, Temperaturen,
Energie geladen/entladen und Wirkungsgrad (aus den Energie-Einstellungen, darunter dieselben Werte laut BMU, je Turm),
Zellen im Ausgleich, Firmware, Parameter-Tabelle (PT) und Status. Bei mehreren Türmen gibt es je Turm
eine Spalte und „Gesamt“. Darunter die **Module** (bis 8 je Turm, bei mehreren Türmen per Reiter BMS 1 | 2 | 3) mit
Modulspannung, Umin/Umax, Uav/Udiff, Temperatur, Ausgleich und geschätztem SOC – das schwächste Modul ist gelb bzw. rot
markiert. **„Als Text kopieren“** legt die Tabelle in die Zwischenablage, z. B. für einen Forumsbeitrag. Ganz unten
steht, welche Fassung der Browser gerade ausführt – „Akku-Zellen 0.36.0 · Paket 1.49.0“ (das Paket nur, wenn es über
die eine Paket-Ressource geladen wird); dieselbe Zeile steht am Ende des kopierten Textes.

### Neuere Firmware von BYD anzeigen

Ab Paket 1.79.5 steht in der Zeile „Firmware BMU / BMS“ auch, ob BYD eine neuere anbietet, z. B. „neuer bei BYD:
BMU 3.27“. Ab Paket 1.80.5 steht dort auch „laut BYD aktuell: BMU · BMS“, wenn du die neueste hast. Die Auskunft kommt aus byd_hvs (ab 0.5.0) und ist dort ab Werk **aus**. So schaltest du sie ein:

1. **Einstellungen → Geräte & Dienste → BYD HVS Battery** öffnen und das Gerät wählen.
2. Bei den Entitäten auch die deaktivierten anzeigen: unten in der Liste auf „+… deaktivierte Entitäten“ klicken. „BMU
   Firmware“ und „BMS Firmware“ gibt es zweimal: Gemeint sind die zwei, deren Entitäts-ID mit `update.` beginnt. Beide
   **aktivieren**.

Danach fragt byd_hvs einmal am Tag bei BYD im Internet nach, welche Firmware es gibt.

**Steht in der Zeile nichts dabei,** hat das einen dieser Gründe:

- Die beiden Entitäten sind aus. Ist nur eine an, steht nur für diese etwas da.
- BYD hat noch nie oder seit einer Woche nicht mehr geantwortet, oder byd_hvs kann die installierte Fassung nicht lesen.
- Du hast die neuere Fassung in Home Assistant übersprungen.
- Das Paket ist älter als 1.80.5: Dann steht auch bei aktueller Firmware nichts da.

**Einspielen** lässt sich die Firmware nur mit der BYD-App „Be Connect“, nicht aus Home Assistant. Neuer heißt nicht immer
besser: BYD veröffentlicht nicht, was sich ändert. Frag vorher am besten deinen Installateur oder im Forum nach.

## Paket

![Paket](bilder/de/41-paket.png)

Knopf **„Paket“** ganz rechts in der Leiste von Akku-Zellen (in der Neo-Ansicht rechts neben „Steuerung“) und oben
rechts in der Akku-Steuerung, ab Paket 1.55.0: für die Fehlersuche alles auf einen Blick.

- **Karten:** alle Karten des Pakets und die Blueprints, je mit kurzem Inhalt, der Version, die der Browser gerade
  ausführt, und der Version auf dem Server. Die Markierung neben dem Namen sagt, welcher Knopf eine Karte braucht
  (Bilanz, Steuerung). Status: *aktuell*; *alt – Seite neu laden* (der Browser führt eine ältere Fassung aus seinem
  Zwischenspeicher aus); *nicht eingebunden* (die Karte ist nicht geladen – bei Daten-Import oder Reiter oft gewollt);
  *mehrfach geladen* (das Paket ist zweimal eingetragen, z. B. die Lade-Datei und eine alte einzelne Ressource – dann
  läuft die zuerst geladene Fassung, auch wenn sie älter ist; den überzähligen Eintrag unter Einstellungen →
  Dashboards → ⋮ → Ressourcen löschen). Karten von vor Paket 1.55.0 melden keine Version („läuft, meldet keine
  Version“).
- **Unter 2.0 mit noch installiertem Karten-Paket von 1.x** (ab Paket 1.65.0): 2.0 bringt alle Karten selbst mit; das
  Karten-Paket von 1.x lädt sie ein zweites Mal. Dann steht oben ein grauer Hinweis „Das Karten-Paket von 1.x … ist
  noch installiert“ mit dem Weg zum Entfernen (Marketplace → „HA BYD HVS/HVM Logger – Karten“ → Deinstallieren, bzw.
  von Hand eingetragen: die Ressource `ha-byd-hvs-hvm-logger.js` löschen), die Karten stehen grau als *zweimal geladen*
  und zählen nicht als Punkt am Knopf. Ist eine Karte zusätzlich noch einzeln eingetragen, bleibt sie orange. Den
  Hinweis zeigt nur eine Akku-Zellen ab 0.52.0 – läuft die ältere Fassung aus dem Paket von 1.x zuerst, steht dort wie
  bisher orange „mehrfach geladen“.
- **Unter 2.0 mit einzeln eingetragenen Karten** (ab Paket 1.79.1): Stehen Karten von 1.x noch einzeln unter Ressourcen, zum Beispiel
  `/local/akku-zellen/akku-zellen-card.js`, sind sie ebenfalls grau als *zweimal geladen*, und der Hinweis oben nennt die Dateien, deren
  Zeilen du dort löschen kannst. Orange bleibt eine Karte, wenn eine ältere einzelne Fassung zuerst läuft und die von 2.0 verdeckt, oder
  wenn sie öfter als zweimal geladen ist.
- Die **Version auf dem Server** kommt aus der Lade-Datei des Pakets; sind die Karten einzeln eingebunden, liest das
  Fenster den Anfang jeder Datei. Ob die **Blueprints** in Home Assistant aktuell sind, sieht nur ein Admin (wie
  „Blueprints aktualisieren“ in der Akku-Steuerung). Unter 2.0 (BYD HVS/HVM Manager, ab Akku-Zellen 0.58.1) steht dort, ob noch
  Automationen aus diesen Blueprints an sind. „Noch gebraucht“ heißt: Lass die Blueprints in Home Assistant. Was 2.0 schon
  selbst steuert, zeigt die Akku-Steuerung.
- **Integrationen:** byd_hvs (nötig) und die Begleit-Integration mit Version und ob sie eingerichtet sind; „… verfügbar“
  steht nur da, wenn der Marketplace ein Update anzeigt. Unter 2.0 (ab Paket 1.66.0) steht die Begleit-Integration von
  1.x grau als *von 2.0 ersetzt – deaktiviert lassen, nicht löschen* (für den Weg zurück zu 1.x); läuft sie noch mit
  Entitäten neben 2.0, orange: *deaktivieren*. Ist sie nicht installiert, fehlt die Zeile.
- **Umgebung:** Home-Assistant-Version, Sprache, Browser oder App, Admin, wie die Karten geladen werden, Akku-Typ mit
  Türmen und Modulen.
- **Sensoren von byd_hvs** (ab Paket 1.56.0): welche Sensoren die Karte für Ladestand, Leistung, Spannung,
  Temperatur, Gesundheit, Zähler, Firmware usw. nutzt – *gefunden*, *unter anderer ID gefunden* (die ID steht gekürzt
  daneben), *eigene Angabe (entities:)*, *ausgeschaltet*, *da, liefert nichts* oder *nicht gefunden*. Fehlt ein Wert
  der Kacheln oben, wird die Zeile orange; *ausgeschaltet* bleibt grau (kann gewollt sein). Ist alles gefunden, steht
  dort nur „✓ alle 16 gefunden“ zum Aufklappen. Siehe [Wenn etwas nicht klappt](#wenn-etwas-nicht-klappt).
- **„Für Fehlersuche kopieren“** legt alles als Text in die Zwischenablage – ohne Seriennummer, Adressen, Namen und
  Entitäts-IDs, darf so ins Forum, in eine PN oder ein GitHub-Issue. Daneben **„Seite neu laden“**.
- Ein **oranger Punkt** am Knopf erscheint nur, wenn etwas nicht passt. Was nur übers Netz geht (Integrationen,
  Blueprints, Dateianfänge), prüft das Fenster erst beim Öffnen – der Punkt kann also auch erst danach kommen.
  `paket: false` blendet den Knopf aus.
- In der **Akku-Steuerung** sitzt der Knopf oben rechts im Kopf, neben dem Modus (in der Seitenansicht `layout: page`
  oben rechts neben der Überschrift), und öffnet dasselbe Fenster mit
  denselben Prüfungen („diese Karte“ steht dann bei der Akku-Steuerung). Fenster und Texte kommen aus der
  Akku-Zellen-Karte: Ist sie nicht geladen, gibt es den Knopf dort nicht. Wo die Steuerung eingebettet ist (Fenster
  „Steuerung“ in Akku-Zellen, Neo-Ansicht), hat nur die Leiste darüber den Knopf. Abschalten: `paket: false` in der
  Akku-Steuerung (im Formular unter „Weitere Einstellungen“).

## Modul nachrüsten oder tauschen

![Modul nachrüsten oder tauschen](bilder/de/12-modul-nachruesten.png)

Im Fenster „Akku-Info“ unten: **„Modul nachrüsten …“**. Es zeigt, ob der Akku auf dem richtigen Stand für ein neues
Modul ist. BYD verlangt (Service Guideline V1.5, Abschnitte 2.7 und 3.2): neues Modul nur bei
**25–35 %** einsetzen, alle Module eines Turms höchstens **5 %** auseinander, neue Module kommen mit etwa 30 %. Sonst
drohen vorübergehender Kapazitätsverlust und Sprünge im Ladestand. Das gilt auch beim Tausch eines Moduls.

- **Ziel-Ladestand:** Standard 30 %. Wer die Tabelle aus der BYD-Anleitung hat (gemessene Spannung des neuen Moduls →
  Ladestand), trägt den Wert von dort ein. Das Fenster ist Ziel ± 5 %.
- **Oben** steht „Bereit zum Einbau“ oder wie weit noch zu entladen bzw. zu laden ist (mit ungefähren kWh).
- **Zustand:** Ruhespannungen sind erst nach 10 min ohne Laden/Entladen vergleichbar.
- **Zuletzt voll geladen:** aus der Langzeitstatistik des Ladestands (sonst aus dem Tagesarchiv). Der Ladestand des BMS
  stimmt nach einem Vollladen am besten – darum vorher einmal auf 100 % laden.
- **Module:** Spannung, Ø je Zelle und Abstand zum Turm-Ø. Wer die Spannung des neuen Moduls mit dem Multimeter misst,
  sieht es als eigene Zeile zum Vergleich. Nur Gegenprobe: Zwischen 10 und 95 % ist die Ruhespannung von LFP sehr
  flach, und Multimeter haben oft 0,5 % Toleranz oder mehr – entscheidend ist der Ladestand.
- Bei mehreren Türmen den Turm wählen, in den das Modul kommt. Ziel und Messwert merkt sich das Gerät.

**Anfahren und halten** (nur Fronius GEN24 mit Laden & Halten und der Automation „Ladesperre“ aus Schritt 9; nur
Admins): „Halten bis“ wählen (z. B. bis der Installateur da ist), „Starten …“, bestätigen. Liegt der Akku unter dem
Ziel, lädt er aus dem Netz darauf; liegt er darüber, entlädt ihn der Hausverbrauch bis dorthin (je nach Verbrauch
einige Stunden). Danach halten ihn die Notstromreserve nach unten und eine **Ladesperre** nach oben, damit PV ihn
nicht wieder auflädt. „Beenden“ oder die Uhrzeit stellt alles zurück (Reserve, Steuermodus, Ziel-Ladestand). Läuft
dann gerade das Vollladen oder „Entladen“ von Hand, steht der Ziel-Ladestand erst danach wieder auf dem alten Wert
(ab 1.61.5).
Wichtig: Die Ladesperre ist eine Modbus-Einstellung – **fällt Home Assistant aus, bleibt das Laden gesperrt**, bis
jemand den Steuermodus wieder auf `auto` stellt. Eine Option der Fronius-Integration kann das abfangen (siehe
[Wenn Home Assistant ausfällt](../fronius-gen24/README.md#wenn-home-assistant-ausfällt)). Bei Stromausfall gibt der
Wechselrichter nur das Entladen frei. Noch nicht an einer echten Anlage getestet: vorher den Test „Ladesperre testen“ aus
der Fronius-Anleitung machen.

Ohne Fronius geht es z. B. mit der Steuerung des eigenen Wechselrichters oder indem man wartet, bis der Hausverbrauch
den Akku leert. Den Einbau macht am besten der
Installateur (Fachbetrieb) nach der BYD-Anleitung, denn an den Modulen liegt lebensgefährliche Spannung an; danach in BYD Be Connect die Modulzahl anpassen. Anschließend zeigt die Karte das
neue Modul. Danach den Akku einmal voll laden.
Ausblenden: `retrofit: false`.

### Nach dem Einbau

Nach dem ersten Vollladen, wenn der Akku das nächste Mal fast leer ist (unter etwa 10 %), prüfen, ob die neuen Module zu den
alten passen – in den Modulkästen und unter [Verlauf & Bericht](#verlauf--bericht). Hatten sie beim Einbau weniger Ladung als die alten, sieht das so aus:

- Fast leer stehen die Zellen der neuen Module **deutlich tiefer** als die der alten; innerhalb jedes Moduls liegen sie eng
  beieinander. In der Mitte sieht man davon wenig, dort ist die Spannung von LFP sehr flach.
- Die Anzeige des Ladestands **springt**: beim Laden oben plötzlich auf 100 %, beim Entladen plötzlich nach unten.
- Es kommt **weniger Energie** heraus als erwartet: Leer ist der Akku, sobald das Modul mit der wenigsten Ladung leer ist,
  voll, sobald das mit der meisten voll ist.

**Was hilft:** Das BMS gleicht die Module von selbst an, aber mit wenig Strom. Ein großer Unterschied braucht **Wochen**.
Steht der Akku meist fast leer (Winter), gleicht das BMS kaum aus, dann dauert es länger. Den Akku normal benutzen und
regelmäßig voll laden; die Module einzeln laden muss man nicht. Ob es vorangeht, zeigt der Vergleich über mehrere Wochen: Der Abstand der neuen
Module bei fast leerem Akku wird kleiner.

**Messen (experimentell):** Zwei [Sensoren der Begleit-Integration](#6-warnung-aufs-handy) helfen, beide ab Werk ausgeschaltet:
„Rückstand je Modul“ schätzt, wie viel Ladung einem Modul fehlt; „Ausgleich aufgeholt“ rechnet, wie viel das BMS in 30 Tagen
ausgeglichen hat. Bei großem Rückstand und kurz nach einem Umbau sind sie nicht geprüft.

- **Modul dazu:** „Ausgleich aufgeholt“ zählt nur Tage mit der neuen Modulzahl, „Rückstand je Modul“ fängt neu an zu lernen.
- **Modul ausgebaut:** Ab Begleit-Integration 1.6.3 fängt „Rückstand je Modul“ nach etwa einem Tag von selbst neu an zu lernen. Bis 1.6.2
  kam rund zehn Tage lang kein Wert.
- **Modul getauscht** (gleiche Zahl): Ab Begleit-Integration 1.6.0 trägst du den Tag unter Einstellungen → Geräte & Dienste →
  BYD HVS/HVM Logger → **Konfigurieren** bei „Modul getauscht am“ ein. Dann zählen beide nur, was danach kam, und „Rückstand je
  Modul“ lernt neu. Ohne das Datum merken beide den Tausch nicht: „Ausgleich aufgeholt“ enthält 30 Tage lang noch das
  alte Modul. „Rückstand je Modul“ rechnet noch einige Monate zum Teil mit dessen Werten, auch der Dauerverlust kann dann
  falsch sein. So lange beiden nicht vertrauen.

**Wird es nach einigen Wochen nicht besser,** schaltet der Akku ab oder meldet er Fehler: den Installateur oder BYD fragen.
Module wieder ausbauen und einzeln angleichen ist Arbeit für den Fachbetrieb – an den Modulen liegt lebensgefährliche Spannung an, und
alle Module müssen beim Zusammenstecken wieder bei 25–35 % stehen, höchstens 5 % auseinander.

Wie schnell das BMS ausgleicht und wann es das tut, ist nur an einer einzigen HVS beobachtet und keine Angabe von BYD. An
anderen Anlagen, besonders HVM, kann es anders sein.

## Verlauf & Bericht

![Verlauf & Bericht](bilder/de/13-verlauf-bericht.png)

Im Fenster „Akku-Info“ unten: **„Verlauf & Bericht …“**. Oben fünf Ansichten: **Module**, **Zellen**, **Ausgleich**
und **Kapazität** (brauchen das Tagesarchiv, Schritt 7) sowie **Zyklen** (ab Akku-Zellen 0.46.0, nur aus der Statistik
von Home Assistant); Zeitraum 7, 14, 30, 90, 365 Tage oder alles (7 und 14 ab Akku-Zellen 0.37.0; „Zyklen“ ohne
„alle“), bei mehreren Türmen per Reiter.

**Module**

- **Diagramm:** für jeden Tag der Abstand jedes Moduls zum Median seines Turms beim **tiefsten Ladestand des Tages** –
  wahlweise die **tiefste Zelle** des Moduls oder der **Ø** seiner Zellen. Bei leerem Akku zeigen sich schwache Module
  und Zellen am deutlichsten; ein gesundes Modul liegt nahe 0. Punkt antippen zeigt Tag, Wert und Ladestand.
- **Tabelle:** je Modul der erste und der letzte Wert im Zeitraum und die Änderung (gelb ab −20 mV, rot ab −50 mV).
- **Nach einem Modultausch** sollte sich das neue Modul hier an die anderen angleichen.

**Zellen**

![Zellen](bilder/de/16-verlauf-zellen.png)

Für ein Modul (Standard: das schwächste) der Abstand **jeder Zelle** zum Median ihres Turms beim tiefsten Ladestand des
Tages – so sieht man, welche Zellen nachlassen und seit wann. Standardmäßig nur **Tage, an denen der Ladestand bis 10 %
fiel**: Je tiefer der Ladestand, desto größer die Abstände, nur solche Tage sind vergleichbar („alle Tage“ schaltet um).
Farbig die vier schwächsten Zellen, grau die übrigen; die Tabelle vergleicht je Zelle den Median der ersten und der
letzten 7 Tage. Sind weniger als 14 Tage im Zeitraum (etwa bei 7 oder 14 Tagen), werden Anfang und Ende gleich lang und
ohne Überschneidung verglichen – die Spaltenköpfe und ein Hinweis nennen die Zahl der Tage; bei nur einem Tag gibt es
keinen Vergleich. Der Zustandsbericht enthält das für das schwächste Modul jedes Turms. Braucht das Archiv-Skript ab 1.3.0.

Dazu im Zustandsbericht (ab Paket 1.56.0) die **Zell-Rangliste** für alle Module: je Modul die drei Zellen, die an
denselben Tagen am häufigsten die tiefste bzw. die höchste Spannung im Modul hatten, mit der Zahl der Tage (z. B.
„M1.15 84×“). Bei Gleichstand zählt der Tag für jede dieser Zellen; haben weitere Zellen so viele Tage wie die
dritte, steht „+2 weitere mit 8×“ dahinter. Ist fast immer dieselbe Zelle die tiefste, ist sie
die schwächste des Moduls – für eine Reklamation brauchbar; wechselt es von Tag zu Tag, ist das unauffällig. „Höchste“
gilt beim tiefsten Ladestand, nicht beim Volladen.

![Zell-Rangliste](bilder/de/42-zell-rangliste.png)

**Ausgleich**

![Ausgleich](bilder/de/14-verlauf-ausgleich.png)

Beim Ausgleich (Balancing) entlädt das BMS einzelne Zellen über Widerstände – die, die höher stehen als die übrigen.
Das Diagramm zeigt je Modul, wie viele **Minuten am Tag** seine Zellen im Schnitt ausgeglichen wurden (gleitend über
7 Tage – auch über den Beginn des Zeitraums hinaus, ab 0.37.0), die Tabelle den Schnitt, an wie vielen Tagen
überhaupt und wie viele Zellen. **Ein Modul, das kaum
ausgeglichen wird, während die anderen viel ausgeglichen werden, steht tiefer als die übrigen** – die Karte weist
dann darauf hin. Ob sich das Ausgleichen nach einem Firmware-Update ändert, lässt sich an den Markierungen ablesen.

**Kapazität**

![Kapazität](bilder/de/15-verlauf-kapazitaet.png)

- **Gemessen:** die Energie, die zwischen **leer** und **voll** wirklich in den Akku hinein- bzw. aus ihm herausging.
  Leer heißt: Die tiefste Zelle erreicht ≈ 2,85 V – dort setzt das BMS seinen Ladestand auf 1 %. Voll heißt: Die
  höchste Zelle erreicht ≈ 3,65 V – dort setzt es ihn auf 100 %. Genau zählt das Archiv als leer: tiefste Zelle
  ≤ 2,865 V bei unter 30 % oder Ladestand ≤ 2 %; als voll: höchste Zelle ≥ 3,64 V (ab 70 %) oder Ladestand ≥ 99,5 %.
  Blau = geladen leer → voll, orange = entnommen
  voll → leer. Eine Messung entsteht, wenn auf „leer“ ein „voll“ folgt (oder umgekehrt), alle Archivtage dazwischen
  vollständig sind und kaum Energie in die Gegenrichtung floss. Im Sommer wird der Akku selten leer – dann gibt es
  wenige Messungen.
- **Ungefähre Messungen mit „≈“** (ab Akku-Zellen 0.58.0, mit Begleit-Integration 1.6.2 oder Archiv-Skript 1.9.0): Beendet zum
  Beispiel die Entlade-Bremse das Entladen, wird der Akku nur **fast leer**. Kam die tiefste Zelle bei unter 30 % auf ≤ 3,05 V, zählt das
  als ungefähre Messung: in der Tabelle „fast leer“ und „≈“, im Diagramm ein hohler Punkt. Das letzte Stück bis ganz leer fehlt,
  darum ist der Wert meist etwas zu klein. Gibt es zum selben „voll“ eine genaue Messung, zählt nur die. Der Sensor „Nutzbare
  Kapazität“ und die Frühwarnung rechnen weiter nur mit genauen Messungen. Ältere Tage trägt der nächtliche Lauf nach.
- **Keine neue Zeile?** Liegt die letzte genaue Messung mehr als 7 Tage zurück, sagt die Karte unter der Tabelle, wann der Akku
  zuletzt ganz leer und zuletzt voll war und woran es liegt (ab Akku-Zellen 0.58.0).
- **Tabelle der Messungen** (ab Akku-Zellen 0.49.0): **kWh netto** = gemessene Energie ohne die Gegenrichtung,
  **kWh brutto** = alles ab Lade- bzw. Entladebeginn (netto + Gegenrichtung) – das passt zu „rein“ bzw. „raus“ der Zähler
  über dieselbe Zeit. **SOC-Anzeige (vor Korrektur)** ist der Ladestand, den das BMS zeigte, als leer bzw. voll erkannt
  wurde – z. B. „7 → 100 %“ heißt nicht „von 7 % geladen“. Kennt das BMS-Log den Sprung an diesem Ende, steht darunter
  „korrigiert 1 → 100 %“: Darauf setzte das BMS gleich danach, von dort ging es los.
- **Gleiche Zähler wie die Kachel:** Die Kapazität rechnet mit den Akku-Zählern aus den Optionen der Begleit-Integration
  (sonst mit dem BMS), die Kachel „rein / raus“ mit den Akku-Zählern der Energie-Einstellungen. Ohne Akku in den
  Energie-Einstellungen nimmt die Kachel ab 0.49.0 die Zähler der Begleit-Integration (vorher die BMU). Rechnen beide
  trotzdem mit verschiedenen Zählern, sagt es die Zusammenfassung.
- **Noch keine Messung?** Den Akku einmal ganz leer fahren – am besten mit kleinem, gleichmäßigem Strom (≈ 0,2 C, bei
  12,8 kWh etwa 2,6 kW), bis das BMS auf 1 % springt – und danach ohne Unterbrechung voll laden (oder umgekehrt).
  Stoppt der Wechselrichter vorher an seinem Mindest-Ladestand oder an der Notstromreserve, entsteht kein Leer-Punkt;
  wer sie dafür senkt, stellt sie danach wieder zurück. Ab Akku-Zellen 0.43.1 steht das auch in der Karte. Schritt für
  Schritt: [Kapazität messen](#kapazität-messen-test-von-hand).
- **Zum Vergleich:** die Nennkapazität (Akkutyp × Modulzahl; ohne Sensor „Type“ ab 1.56.0 aus der Zellzahl je Modul) und gestrichelt die Energie, die beim Entladen je 100 %
  der SOC-Anzeige herauskam (zwischen 30 und 95 %, Mittel über 30 Tage) – stimmt die Anzeige, liegt sie bei der
  nutzbaren Kapazität. Dazu in der Zusammenfassung die Gesundheit (SoH) laut BMS.
- **Sprung des Ladestands an den Enden** (unteres Diagramm, aus dem BMS-Log): Wie viele Prozentpunkte lag das BMS
  daneben, als es „leer“ (rot) bzw. „voll“ (grün) erkannte? Zeigt es bei leerem Akku z. B. noch 13 % und setzt dann
  auf 1 %, rechnet es mit mehr Energie, als die schwächste Zelle hergibt.
- **Feinkalibrierung** (violett im selben Diagramm, ab Paket 1.46.0): Bei kleinem Strom schätzt das BMS seinen
  Ladestand neu („angezeigt → Ziel“) und führt die Anzeige langsam nach. Gezeigt wird angezeigt minus Ziel – plus heißt
  wie bei „unten“: Es zeigte mehr, als drin war. Hilfreich bei Anlagen, deren Akku nie ganz leer wird (der
  Wechselrichter stoppt vorher beim Mindest-Ladestand): Dort bleiben die Messungen oben und die roten Punkte leer, die
  Feinkalibrierungen kommen aber regelmäßig. Ein Hinweis, keine Messung der Kapazität – das Ziel stimmt nicht immer;
  manchmal folgt binnen eines Tages doch noch „leer“ (steht dann beim Überfahren des Punkts, ebenso, wo das Nachführen
  endete).
- Darüber eine Zusammenfassung: letzte Messungen in kWh und Prozent der Nennkapazität, Energie je 100 % der
  SOC-Anzeige, Gesundheit laut BMS, Durchsatz im Zeitraum (≈ volle Zyklen), der letzte Sprung unten und die letzte
  Feinkalibrierung.

**Zyklen**

![Zyklen](bilder/de/43-verlauf-zyklen.png)

- **Ein Zyklus** läuft von einem Tiefpunkt des Akkus bis zum nächsten. Dazwischen muss mindestens ein Fünftel der
  Nennkapazität geladen und wieder entnommen worden sein (bei 12,8 kWh 2,6 kWh) – eine Wolke am Nachmittag, kurzes
  Netzladen oder Stillstand zerteilen ihn darum nicht. Im Sommer dauert ein Zyklus meist etwa einen Tag, im Winter oft
  mehrere. Gerechnet wird aus den Stundenwerten derselben Akku-Zähler wie „rein / raus“ (Energie-Einstellungen,
  `battery:`, ab 0.49.0 die der Begleit-Integration, sonst BMU) – das Tagesarchiv braucht es dafür nicht. Damit ein Zyklus am Anfang des Zeitraums gleich
  herauskommt wie mitten darin, rechnet die Karte 14 Tage davor mit.
- **Tabelle:** je Zyklus Anfang, Dauer, rein, raus, Wirkungsgrad, Ladestand am Anfang → Ende und das Ende; oben der
  laufende (kursiv). Zeitraum 7, 14, 30, 90 oder 365 Tage; die Tabelle zeigt die letzten 60, die Zusammenfassung
  zählt alle.
- **Wirkungsgrad** nur, wenn der Ladestand am Anfang und am Ende höchstens 3 Punkte auseinanderliegt (aus der Statistik
  des Ladestand-Sensors: an jeder Grenze der kleinste Wert der Stunde davor und danach). Den Unterschied rechnet die
  Karte mit der Nennkapazität ein: Was am Ende mehr im Akku ist, zählt zu „raus“, was fehlt, wird abgezogen. Zyklen mit
  langem Stillstand haben einen kleineren Wirkungsgrad – der Akku braucht auch dann Strom. Sonst steht „–“.
- **„!“** (Maus darauf oder antippen nennt den Grund): Lücke in der Statistik (die Werte sind zu klein), Zählersprung
  (eine Stunde mit mehr als einem ganzen Akku zählt nicht) oder mehr raus als rein, auch nach Einrechnen des
  Ladestands (mehr als 2 Punkte daneben) – dann stimmt ein Zähler nicht.
- **Zusammenfassung:** abgeschlossene Zyklen und ihre Dauer im Schnitt, rein/raus je Zyklus im Schnitt, der
  Wirkungsgrad über alle Zyklen mit Wert (nach Energie gewichtet) und der laufende Zyklus.

**Markierungen** in allen Diagrammen: **FW** = Firmware-Update, **SN** = Seriennummer geändert (Modul getauscht?),
**!** = Fehler laut BMS – aus dem BMS-Log (Schritt 8). Kleine Striche unten bzw. oben: leer bzw. voll laut BMS.
**Rote Punkte** unten: Zwangsnachladungen – der Ladestand fiel unter den Mindest-Ladestand des Wechselrichters, und er
lud aus dem Netz nach (aus der Langzeitstatistik; Mindest-Ladestand mit `forced: { reserve: 5 }`, aus mit
`forced: false`).
Eigene Markierungen, z. B. für einen Modultausch, in der Kartenkonfiguration:

```yaml
history_marks:
  - { date: 2026-12-05, text: Modul 1 getauscht }
```

**Zustandsbericht:** „Bericht herunterladen (HTML)“ erzeugt eine Datei mit aktuellen Werten, Modulen, den Diagrammen
aller drei Ansichten mit Tabellen, der Zell-Rangliste je Modul, den Markierungen, dem Trend der schwächsten Zelle
und der Zusammenfassung des
BMS-Logs. Im Browser öffnen und als PDF drucken – z. B. für den Installateur oder eine Reklamation bei BYD. „Als Text
kopieren“ legt das Wichtigste als Text in die Zwischenablage.

In den Diagrammen des Fensters (ab Akku-Zellen 0.41.0) und im geöffneten Bericht (ab 0.40.0): **mit der Maus über ein
Diagramm fahren** (am Handy antippen oder ab Akku-Zellen 0.41.1 mit dem Finger seitlich darüberwischen; das Kästchen
steht dann über dem Finger und bleibt nach dem Loslassen, bis man daneben tippt oder scrollt) – eine senkrechte Linie springt auf den nächsten Tag, ein Kästchen zeigt alle Werte dieses Tages: Datum, Ladestand, je Modul
bzw. Zelle der Wert (der schwächste fett, über der Warn- bzw. Alarmschwelle gelb bzw. rot) und Markierungen des Tages.
Im Bericht (ab Akku-Zellen 0.42.0) erklären sich außerdem **gepunktet unterstrichene Begriffe** – Tabellenköpfe,
Bildunterschriften, Trend – und **die Zahlen in deren Zeilen und Spalten** auf dieselbe Weise: überfahren oder antippen, ein Kästchen
nennt in 1–2 Sätzen, was gemeint ist (bei Zahlen mit Modul bzw. Zelle und Tag; gelbe und rote Felder nennen dazu ihre
Schwelle). Nochmal tippen, daneben tippen oder scrollen blendet es aus. Beim Drucken bleibt davon nichts sichtbar.

Die Kennzahlen schreibt das Archiv-Skript jede Nacht – für „Ausgleich“ und „Kapazität“ ab Version 1.2.0; ältere Tage
rechnet es nach und nach (bis zu 25 s je Lauf) aus den Tagesdateien nach. Ausblenden: `history: false`.

### Kapazität messen (Test von Hand)

Für eine Messung unter „Kapazität“ muss der Akku einmal von voll bis leer und wieder voll. Im Alltag passiert das
selten. So geht es gezielt, mit ≈ 0,2 C (Nennkapazität in kWh × 0,2 = Leistung in kW, bei 12,8 kWh etwa 2,6 kW) –
jede Richtung dauert dann etwa 5 Stunden. Erprobt einmal an einer Fronius-Anlage mit zwei HVS-Türmen; HVM, drei
Türme und andere Wechselrichter sind ungeprüft.

**Mit dem Knopf (ab 1.63.0):** Auf der Seite „Steuerung“ (für Admins, ganz unten) gibt es „Kapazität messen …“. Nach
einer Rückfrage stellt er Schritt 2 für dich um: jede der unten genannten Funktionen, die auf „Aktiv“ steht, auf
„Beobachten“ (Vollladen auf „Erinnern“), und merkt sich, welche es waren. Dann zeigt die Seite die Schritte mit Haken –
voll, leer, wieder voll erkennt sie am Ladestand. Ist der Akku wieder voll, stellt die geöffnete Seite die Stufen
zurück; ist sie dann zu, macht es der Knopf „Stufen zurückstellen“ (auch oben in „Was gerade passiert“). Zurück auf
„Aktiv“ kommt nur, was noch so steht, wie der Test es gestellt hat. Die Regel im Wechselrichter (Schritt 3) und das
Laden legst du weiter selbst an: **Home Assistant schreibt dabei nichts an Akku oder Wechselrichter.** Gesperrt ist der
Start bei Notstrom, während Laden & Halten läuft und solange eine der Funktionen gerade eingreift. Braucht den Helfer
„Akku Kapazitätstest“ („Helfer anlegen“). „Alles zurücksetzen“ beendet den Test; die Stufen bleiben dann umgestellt.
Ohne Statistik des Ladestands erkennt die Seite die Schritte nur, solange sie offen ist. `capacity_test_entity: false`
blendet den Teil aus; mit der Integration „BYD HVS/HVM Manager“ (2.0) fehlt er.

**Vorher bedenken**

- Der Test tut absichtlich, was die Entlade-Bremse sonst verhindert: Die schwächste Zelle geht unter Last bis
  ≈ 2,85 V, erst dann setzt das BMS auf 1 %. Das BMS schützt sich dabei selbst; im BMS-Log kann eine Warnung
  „Cells UnderVoltage“ stehen. **Nicht bei einem Akku mit auffälligem Modul** (gelbe oder rote Werte, offene
  Reklamation) – dann vorher mit dem Installateur klären.
- Am Ende ist der Akku leer, für Notstrom bleibt nichts. Nicht vor angekündigten Abschaltungen oder Unwettern.
- Was das Haus beim Entladen nicht braucht, geht ins Netz.
- „Entladen“ in der Akku-Steuerung taugt dafür nicht: Es endet beim Ziel-Ladestand (mindestens 10 %), und manche
  Wechselrichter nehmen das Entladen ins Netz gar nicht an.

**Schritte (Fronius GEN24)**

1. **Voll laden** – mit PV oder in der Akku-Steuerung mit „Laden aus Netz“, Ziel 100 %. Voll ist er, wenn das BMS
   100 % zeigt.
2. **Automatiken pausieren** (oder der Knopf „Kapazität messen“, siehe oben)**:** notieren, welche Funktionen der
   Akku-Steuerung auf „Aktiv“ stehen, und sie für den Test auf „Nur beobachten“ stellen. Vor allem die **Entlade-Bremse** (hebt sonst kurz vor leer die Notstromreserve an)
   und die **Kalibrierhilfe** (begrenzt sonst die Entladeleistung), ebenso Reserve nachführen, Winter-Schonung,
   Zeitplan, Vollladen, Ausgleichs-Halten, Lastspitzen und Einspeisen. Laden & Halten darf nicht laufen.
   Lade-Bremse, Lade-Grenze und Sanftes Netzladen bleiben, wie sie sind: Die ersten beiden greifen nur beim Laden aus
   PV ein, Sanftes Netzladen bremst in Schritt 6 kurz vor voll.
3. **Regel im Wechselrichter anlegen:** in der Fronius-Oberfläche unter Energiemanagement → Batteriemanagement
   (zeitabhängige Batteriesteuerung) eine Regel **„Min. Entladeleistung“** mit ≈ 0,2 C, ab jetzt für etwa 6 Stunden.
   „Min.“ erzwingt die Leistung, „Max.“ würde nur begrenzen; über Mitternacht braucht es zwei Einträge. Sonst gilt:
   kein Zeitplan im Wechselrichter neben der Steuerung über Modbus
   ([Fronius-Anleitung](../fronius-gen24/README.md#sicherheit)) – diese Regel ist die Ausnahme, nur für diese Entladung.
4. **Leer abwarten:** Die Karte zeigt „entlädt … (0,20 C)“. Leer ist der Akku, wenn das BMS auf 1 % springt; danach
   lädt der Wechselrichter meist kurz aus dem Netz nach (roter Punkt „Zwangsnachladung“). Hört er vorher an seinem
   Mindest-Ladestand oder an der Notstromreserve auf, entsteht kein Leer-Punkt. Deshalb von voll starten, dann reicht
   es meist; eine höhere Notstromreserve für den Test senken.
5. **Regel löschen** – gleich, nicht erst morgen: Sie läuft ohne Home Assistant und entlädt sonst jeden Tag wieder.
6. **Gleich wieder voll laden:** „Laden aus Netz“ mit ≈ 0,2 C, Ziel 100 %, „Höchstens“ lang genug (z. B. 8 h).
   Gemessen wird nur, wenn „voll“ innerhalb von 7 Tagen auf „leer“ folgt, dazwischen höchstens 15 % der Energie in
   die Gegenrichtung fließen und das Tagesarchiv alle Tage dazwischen vollständig hat – sofort laden ist am sichersten.
7. **Zurückstellen, sobald der Akku wieder voll ist:** die Stufen aus Schritt 2 wie vorher (mit dem Knopf macht das die
   Seite), eine gesenkte Notstromreserve auch (immer von Hand).
8. **Ergebnis am Tag danach** (das Archiv rechnet nachts) unter „Verlauf & Bericht“ → Kapazität: orange = entnommen
   voll → leer, blau = geladen leer → voll.

## BMS-Log ansehen

Nur mit Schritt 8: Knopf **„BMS-Log“** oben rechts in der Karte.

![BMS-Log](bilder/de/06-bms-log.png)

- **Oben:** letzte SOC-Feinkalibrierung (angezeigter Ladestand und Ziel, Anzahl in 30 Tagen), letzter Fehler,
  Abweichung der Akku-Uhr, letzter Lesevorgang.
- **Filter:** Alle, Kalibrierung, Laden/Entladen, Ausgleich, Fehler, System – die Zahl dahinter ist die Anzahl im
  Zeitraum. **Zeitraum:** 7, 14, 30, 90 Tage oder alles.
- **Liste** nach Tagen: Uhrzeit, Ereignis, dazu SOC, Spannung, Strom (− = Laden), tiefste–höchste Zelle,
  Temperaturen. Einen Eintrag antippen zeigt die Rohbytes.
- **Lesen:** Mit der Begleit-Integration wird das Log im eingestellten Abstand gelesen (Standard alle 3 h, Auswahl
  „BMS-Log lesen“ bei der Integration). Oben stehen der **nächste Lesevorgang** und für Admins **„Jetzt lesen“**; die
  neuen Einträge erscheinen ein paar Minuten danach. Öfter als alle 2 h bringt meist nichts, weil der Akku erst nach
  ~1,5 h Ruhe wieder bei den neuesten Einträgen beginnt.
- **Monate:** Der Umschalter oben zeigt statt der Liste eine Tabelle je Monat über das ganze Log: Feinkalibrierungen
  (Grobkalibrierungen in eigener Spalte, wenn es welche gab),
  wie oft und wie weit der Ladestand unten bzw. oben sprang, Ausgleich (Ø Minuten je Zelle und Tag aus dem
  Tagesarchiv), Fehler, Firmware-Updates und Einschalten.

  ![BMS-Log je Monat](bilder/de/20-bms-monate.png)
- Die „SOC calibration fine“ ist die Feinkalibrierung des BMS. Die Zeile nennt den Ladestand, den das BMS gerade
  anzeigt (ganze Zahl, abgeschnitten), und das Ziel laut Zellspannung, z. B. „angezeigt 6 % · Ziel 9 %“ (bis 1.35.0
  „SOC 6 → 9 %“). Der Ladestand springt dabei nicht: Das BMS führt die Anzeige danach schrittweise nach, beim Entladen
  fällt sie dann langsamer oder schneller. Ein „SOC calibration stop“ mit „(Rest)“ nennt, was danach noch offen war.
  In HA sieht man die Kalibrierung darum kaum – das Log ist der einzige Nachweis.
- Die „SOC calibration rough“ (Grobkalibrierung) ist selten. Das BMS hält dabei den Ladestand für deutlich zu hoch und
  setzt ein Ziel, z. B. „angezeigt 50 % · Ziel 21 %“ (ab 1.29.0 entschlüsselt).
- **„Events additional info“** (ab 1.31.0): Zu jedem „Events record“ schreibt das BMS in derselben Sekunde einen
  Zusatzeintrag. Er sagt, **welche Zelle** gerade die höchste und die tiefste Spannung hat und welcher Fühler am
  wärmsten und am kältesten ist – z. B. „Warnung 1: Cells UnderVoltage · SOC 10 % · 507,1 V · höchste Zelle Nr. 55
  (Modul 2) · tiefste Nr. 15 (Modul 1)“. Die Nummern sind die der Karte. Die Namen der Warnungen bleiben englisch wie
  im Log; steht ein „?“ dahinter, ist die Zuordnung dieser Warnung noch nicht an einem echten Log belegt.

## Akku-Bilanz

Knopf **„Bilanz“** oben rechts in der Akku-Zellen-Karte (oder eigene Karte `custom:akku-bilanz-card`), drei Reiter.
Sie rechnet mit der Langzeitstatistik der Energie-Einstellungen (Akku, Netz, Solar) und dem Ladestand – beim Öffnen
dauert das einige Sekunden. Ausblenden: `bilanz: false` in der Akku-Zellen-Karte.

**Bilanz** – was der Akku in Euro bringt

![Akku-Bilanz](bilder/de/17-akku-bilanz.png)

- Grün nach oben: **gesparter Netzbezug** (was der Akku ins Haus abgegeben hat × Bezugspreis). Nach unten: orange die
  **entgangene Einspeisung** (PV-Strom, der in den Akku statt ins Netz ging × Einspeisetarif) und rot die **Ladung aus
  dem Netz** (× Bezugspreis). Der Punkt ist das Ergebnis.
- Oben das Ergebnis dieses Jahres und seit Beginn der Statistik, darunter je Monat oder Jahr die Tabelle.
- Preise je Tag aus den Preis-Sensoren der Energie-Einstellungen (wie bei der PV-Statistik), sonst Festpreise
  (`price_import`, `price_export`). Trägst du in der Karte einen Festpreis ein, gilt er vor allem anderen.
- **Mehrere Netz-Zähler oder Stundenpreise** (z. B. Hoch-/Niedertarif, EDF Tempo, Tibber, Nordpool): Dann rechnet die
  Karte den Bezugspreis je Stunde. Sie nimmt dafür die Kosten, die Home Assistant im Energie-Dashboard je Netz-Zähler
  aufzeichnet: Kosten ÷ kWh ergibt den Preis, der in dieser Stunde wirklich galt, auch wenn sich der Preis später
  geändert hat. Diese Kosten gibt es erst ab dem Tag, an dem die Preise in den Energie-Einstellungen eingetragen
  wurden. Davor gilt der Stundenmittelwert des Preis-Sensors, wenn er Langzeitstatistik hat ([so schaltest du sie
  ein](pv-karten.md#stundenmittelwert-des-preis-sensors-einschalten)). Fehlt auch der, schätzt die Karte ab 1.80.6: Sie nimmt den üblichen
  Preis derselben Uhrzeit aus den nächsten ähnlichen Tagen, für die es einen gibt. Bis 1.80.5 galt dort der Preis von jetzt. Wechselte er
  tagsüber, änderten alte Monate mit der Uhrzeit ihre Euro-Beträge. Bei einem Zähler mit Festpreis gilt wie bisher der Preis, der heute
  eingetragen ist. Stunden ganz ohne Netzbezug nehmen bei mehreren Zählern den Zähler, der um diese Uhrzeit
  meist zählt und an diesem Tag auch gezählt hat (z. B. die Tempo-Farbe des Tages), sonst den Preis derselben Uhrzeit
  am nächsten ähnlichen Tag (Mo–Fr, Sa oder So). Unter der Tabelle steht, ab wann die Kosten zählen. Mit einem festen Preis oder einem
  Preis-Sensor mit `tarife` rechnet die Karte wie bisher je Tag.
- **Einspeisepreis, der sich ändert** (z. B. Börsenpreis): Ab 1.80.0 rechnet die Karte auch ihn je Stunde, aus der Vergütung, die Home Assistant
  je Einspeise-Zähler aufzeichnet (Vergütung ÷ kWh). Fehlt sie, gilt der Stundenmittelwert des Preis-Sensors, sonst ab 1.80.6 dieselbe Schätzung wie beim Bezug. In
  Stunden ganz ohne Einspeisung, wenn der Akku alles nimmt, gilt ohne Stundenmittelwert der Preis derselben Uhrzeit am nächsten ähnlichen Tag.
- Messen die Akku-Zähler auf der Gleichstromseite (z. B. beim Fronius),
  kommen im Haus nur ~95 % an – `discharge_factor: 0.95` rechnet das heraus.

**Lebenslauf**

![Lebenslauf](bilder/de/18-akku-lebenslauf.png)

- Oben über die ganze Statistik („seit …“): geladen, entladen, **Vollzyklen** (Entladung ÷ Nennkapazität) und der
  Wirkungsgrad – aus denselben Akku-Zählern der Energie-Einstellungen wie die Monatswerte darunter und die Kacheln der
  Akku-Zellen-Karte. Die Werte der BMU stehen als Hinweis darunter: Sie misst bei kleiner Last zu wenig Strom (an einer
  HVS 12,8 kWh 81,7 % statt rund 92 % Wirkungsgrad). Mit `totals: bmu` stehen oben wie bisher die BMU-Zähler.
  Mehr raus als rein: Wirkungsgrad „–“ mit Hinweis unter der Tabelle, wie in der Akku-Zellen-Karte (ab Akku-Bilanz 0.4.0);
  ab 0.5.0 nennt der Hinweis auch einzelne Monate, in denen mehr herauskam als hinein – um mehr als einen vollen Akku.
- **Mehrere Akkus in den Energie-Einstellungen** (ab Akku-Bilanz 0.6.8): Die Karte zählt sie zusammen und sagt das dazu. Vollzyklen lassen sich aus
  der Summe nicht ausrechnen, denn die Karte kennt nur die Größe des BYD. Oben stehen darum die Vollzyklen aus der BMU des BYD (fehlt sie: „–“), je
  Monat steht „–“. Bis 0.6.7 teilte die Karte die Energie aller Akkus durch die Größe des BYD, die Zahl war zu hoch.
  - Nur für einen Akku: in der YAML der Karte `battery: { charge: …, discharge: … }` mit seinen zwei Energiezählern. Im Fenster der
    Akku-Zellen-Karte gilt deren Einstellung „Energiezähler dieses Akkus“.
  - Für alle zusammen: `capacity_kwh` mit der Größe aller Akkus.
- Je Monat: Zyklen, Energie, Wirkungsgrad, gemessene **nutzbare Kapazität** (aus dem Tagesarchiv, entnommen /
  geladen), Gesundheit (SoH) und die **Zwangsnachladungen** – die Zahl über dem Balken. Eine Zwangsnachladung: Der
  Ladestand fiel mehr als einen Punkt unter den Mindest-Ladestand des Wechselrichters, und der lud aus dem Netz bis
  dorthin nach (beim GEN24 mit ~415 W, 20–30 min, ~0,2 kWh). Mindest-Ladestand mit `reserve: 5`.

**Passt der Akku?**

![Passt der Akku?](bilder/de/19-akku-passt.png)

- Je Monat die Tage, an denen der Akku **leer** (rot) bzw. **voll** (grün) war; die Zahl darüber: Tage mit beidem –
  an solchen Tagen hätte ein größerer Akku geholfen.
- **Rechnung mit anderer Größe:** Die Karte spielt das letzte Jahr Stunde für Stunde mit einem Akku ohne, halb, 1,5-
  und doppelt so groß durch und zeigt Netzbezug und Kosten im Vergleich. Bringen 50 % mehr deutlich weniger als die
  zweite Hälfte der jetzigen Größe, passt der Akku. Vereinfacht (nur PV-Überschuss laden, keine Leistungsgrenze) – die
  Unterschiede sagen mehr als die absoluten Werte.

## Alles in einer Ansicht: Neu | Klassisch

Statistik, Heatmap, Sonnen-Vorschau und Akku in **einer** Karte mit Reitern – in einer neuen, ruhigeren Oberfläche mit
großen Zahlen. Rechts oben schaltet man zwischen **Neu** und **Klassisch** um (am Handy mit ⇆): „Klassisch“ zeigt dieselben Daten in den
bisherigen Karten. Die Wahl merkt sich jedes Gerät für sich, das Handy kann also anders stehen als der PC.
Ab 1.74.0 steht dort auch **[Neo 3](#neo-3)**, eine dritte Ansicht für Akku und Steuerung.

![Neue Ansicht: Statistik](bilder/de/23-neue-ansicht-statistik.png)

| Akku | Sonnen-Vorschau |
|---|---|
| ![Akku](bilder/de/24-neue-ansicht-akku.png) | ![Sonnen-Vorschau](bilder/de/25-neue-ansicht-vorschau.png) |

| Heatmap | dieselbe Ansicht auf „Klassisch“ |
|---|---|
| ![Heatmap](bilder/de/26-neue-ansicht-heatmap.png) | ![Klassisch](bilder/de/27-ansicht-klassisch.png) |

**Einbauen:** Dashboard → Karte hinzufügen → *Manuell* → eine Zeile genügt:

```yaml
type: custom:reiter-neo-card
```

Am besten in einer eigenen Ansicht mit einem breiten Abschnitt (Abschnitt bearbeiten → Breite). Die Karte nimmt, was es
gibt: Zähler und Prognose aus dem Energie-Dashboard, den Akku aus byd_hvs. **Bestehende Karten und Dashboards bleiben,
wie sie sind** – die neue Ansicht kommt nur dazu, wenn du sie einbaust.

**Oder als eigenes Dashboard – ohne YAML (ab 1.31.0):** Einstellungen → Dashboards → **Dashboard hinzufügen** → unter
„Community-Dashboards“ **BYD Akku** wählen und einen Namen vergeben. Das Dashboard zeigt dieselbe Ansicht und öffnet
auf dem Reiter „Akku“.

![Dashboard hinzufügen: BYD Akku](bilder/de/35-dashboard-auswahl.png)

- **Es richtet sich bei jedem Öffnen selbst ein.** Den Trend zeigt es, sobald es den Kennzahl-Sensor gibt (Schritt 5);
  die Akku-Steuerung und den Reiter „Steuerung“, sobald es die Helfer der Akku-Steuerung gibt (Schritt 9). Anders als
  bei „Karte hinzufügen“ muss man später nichts nachtragen.
- **Ohne Helfer (ab 1.36.0):** Gibt es schon den Speicher-Steuermodus des Wechselrichters (Fronius Modbus, Schritt 9),
  aber noch nicht die Helfer, steht der Reiter „Steuerung“ trotzdem da. Er nennt die fehlenden Helfer; Admins tippen
  auf **Ansehen** und legen sie mit **Anlegen** gleich dort an. Andere Benutzer sehen nur den Hinweis.
- **Es schreibt nichts** und ändert kein anderes Dashboard. Weg damit: Einstellungen → Dashboards → löschen.
- **Anpassen:** im Dashboard ✏ – „Dashboard bearbeiten“ zeigt ab 1.43.0 ein Formular (Home Assistant ab 2024.11):
  Titel, Reiter beim Öffnen (danach merkt sich jedes Gerät den zuletzt angetippten Reiter), „Mit Akku-Steuerung“, Nachkommastellen
  des Ladestands. Für alles Weitere auf den Code-Editor
  umschalten: **Code-Editor anzeigen** (2024.11) bzw. ⋮ → **In YAML bearbeiten** (neuere Versionen). Dort steht die Zeile
  `type: custom:byd-akku`; darunter darf `card:` stehen, mit allem, was `reiter-neo-card` versteht
  ([Einstellungen](pv-karten.md#alles-in-einer-ansicht-neu--klassisch)) – zum Beispiel ein anderer Start-Reiter:

  ```yaml
  type: custom:byd-akku
  card:
    default: statistik
  ```

  Soll nur die **Akku-Karte** anders eingestellt sein (ab 1.31.1): `akku:` mit allem, was `akku-neo-card` versteht
  ([Einstellungen](pv-karten.md#alles-in-einer-ansicht-neu--klassisch)). Das kommt zu dem dazu, was das Dashboard
  selbst findet – es richtet sich weiter selbst ein. Zum Beispiel der Ladestand in ganzen Prozent, oder ein
  Helfer der Akku-Steuerung, der bei dir anders heißt (sonst meldet die Karte „Helfer fehlen“, obwohl nichts fehlt):

  ```yaml
  type: custom:byd-akku
  akku:
    soc_decimals: 0
    control:
      power_entity: input_number.meine_ladeleistung
  ```

  Unter `control:` genügt, was bei dir abweicht – der Rest bleibt, wie gefunden.

  **Ohne Steuerung** (ab 1.36.0): `steuerung: false` lässt den Reiter „Steuerung“ und die Bedienung in der Akku-Karte
  weg, etwa für ein Dashboard nur zum Anschauen:

  ```yaml
  type: custom:byd-akku
  steuerung: false
  ```

  Wer frei umbauen will: im selben Fenster ⋮ → **Kontrolle übernehmen**. Danach ist es ein gewöhnliches Dashboard und
  richtet sich nicht mehr selbst ein.
- **Ältere Home-Assistant-Versionen:** Den Bereich „Community-Dashboards“ gibt es nicht überall (in 2026.11 ist er da,
  in 2024.11 nicht). Dort ein leeres Dashboard anlegen, ✏ → ⋮ → **Raw-Konfigurationseditor**, und nur das eintragen:

  ```yaml
  strategy:
    type: custom:byd-akku
  ```

**Was erscheint wann:** Mit der einen Zeile zeigt die Karte, was ohne weitere Einrichtung da ist. Der Rest kommt erst mit
den passenden Teilen. Updates ändern daran nichts: Sie tauschen nur die Karten aus, deine Einstellungen bleiben.

| Teil | erscheint |
|---|---|
| Statistik, Heatmap, Sonnen-Vorschau | sofort, mit dem Energie-Dashboard |
| Reiter „Akku“ mit Modulen, Akku-Info, Bilanz, „Tag abspielen“ (so weit der HA-Verlauf reicht, meist 10 Tage) | sofort, mit byd_hvs |
| Knopf „BMS-Log“, der volle „Verlauf“ (Module, Zellen, Ausgleich, Kapazität), ältere Tage abspielen | mit der Begleit-Integration (Schritt 3): installieren, unter Geräte & Dienste hinzufügen, Seite neu laden (erscheint sie dort nicht: Home Assistant einmal neu starten). Der „Verlauf“ füllt sich ab der ersten Nacht. Seinen Knopf gibt es auch ohne sie, dann zeigt er nur „Zyklen“. |
| Akku-Steuerung unter den Zellen | nur mit Fronius GEN24 Plus: erst den Fronius-Teil einrichten (Schritt 9), dann im Reiter „Akku“ `control:` eintragen ([Beispiel](pv-karten.md#alles-in-einer-ansicht-neu--klassisch)) |
| Reiter „Steuerung“ | zusätzlich eine Zeile `custom:akku-steuerung-neo-card` in `tabs` ([Eigene Seite „Steuerung“](#eigene-seite-steuerung)) |

**Über „Karte hinzufügen“** (ab 1.29.0): Gibt es die Helfer der Akku-Steuerung schon (`input_select.akku_modus`),
trägt „Reiter Neo“ `control:` und den Reiter „Steuerung“ gleich mit ein, „Akku Neo“ `control:`. Ohne Helfer bleibt es
bei der einen Zeile; ab 1.36.0 kommt der Reiter „Steuerung“ trotzdem dazu, wenn es den Speicher-Steuermodus des
Wechselrichters gibt, und nennt die fehlenden Helfer (Admins legen sie dort an). Name und Beschreibung in der
Kartenauswahl stehen ab 1.36.0 in der Sprache des Dashboards (auf Englisch etwa „Tabs Neo“ und „Battery Neo“). Ab 1.30.0 kommt auch der **Trend** gleich mit, wenn es den Kennzahl-Sensor aus Schritt 5 gibt
(auch bei der Akku-Zellen-Karte). Fehlt die Begleit-Integration, zeigt die Akku-Info Admins unten einen gelben Hinweis
mit Link auf diese Anleitung. Ebenso, wenn es die Helfer der Akku-Steuerung gibt, die Akku-Karte aber kein `control:`
hat; mit `control: false` sagt man der Karte, dass die Steuerung hier nicht gewünscht ist, dann bleibt der Hinweis weg.

**Über „Karte bearbeiten“** (ab 1.43.0): Das Formular von „Alles in einer Ansicht“ zeigt die Reiter zum Ankreuzen, den
Reiter beim ersten Öffnen, den Trend-Sensor des Reiters „Akku“ und die Sprache. „Steuerung“ ankreuzen trägt den Reiter so
ein wie „Karte hinzufügen“. `control:` im Reiter „Akku“ selbst bleibt YAML.

- **Ablesen:** mit dem Finger oder der Maus über ein Diagramm fahren, die große Zahl zeigt dann den Wert an dieser Stelle.
- **Balken antippen** (Statistik, Heatmap) öffnet den Monat, die Woche oder den Tag.
- **Lange Namen in der Heatmap:** Trag bei der Solarquelle im Energie-Dashboard einen **Anzeigenamen** ein, die Heatmap nimmt ihn (ab 1.80.3). Das Feld gibt es
  erst in neueren Versionen von Home Assistant.
- **Akku:** „Verlauf“ öffnet Verlauf & Bericht, „Trend“ klappt die Kurve der schwächsten Zelle aus; Module, „Tag abspielen“,
  Akku-Info und BMS-Log funktionieren wie in der Akku-Zellen-Karte.
- **Steuerung** (ab 1.22.0, nur mit der Akku-Steuerung): ein eigener Reiter neben „Akku“ mit allen Funktionen der
  Akku-Steuerung – siehe [Eigene Seite „Steuerung“](#eigene-seite-steuerung).
- Eigene Einstellungen je Reiter: [pv-karten.md](pv-karten.md#alles-in-einer-ansicht-neu--klassisch).

### Neo 3

Ab 1.74.0 gibt es eine dritte Ansicht für die Reiter **Akku** und **Steuerung**: oben das Ergebnis, einen Tipp tiefer alle Werte. Alle
anderen Reiter sehen aus wie in „Neu“. Die Vorgabe bleibt „Neu“, die Wahl merkt sich jedes Gerät.

- **Am Computer:** rechts oben auf **Neo 3**, **Neu** oder **Klassisch**.
- **Am Handy** und in schmalen Fenstern: ⇆ neben den Reitern, dann eine der drei Ansichten antippen.

![Akku in Neo 3](bilder/de/44-neo3-akku.png)

**Akku**

- **Turmbild:** dein Akku mit seiner echten Zahl an Modulen, gefüllt bis zum Ladestand. Modul 1 ist oben. Mit eingerichteter
  Steuerung zeigt eine gestrichelte Linie die Reserve.
- **Woher der Strom kommt:** Gelb kam von der Sonne, Violett aus dem Netz. Das ist gerechnet, nicht gemessen, und braucht die
  Zähler von Netz und Akku im Energie-Dashboard und ein paar Tage, an denen geladen wurde.
- **Rechts**, am Handy darunter, steht das Ergebnis: Geht es dem Akku gut, und fällt ein Modul auf? Mit eingerichteter Steuerung
  kommt **Reicht** dazu.
- **Antippen:** ein Modul öffnet seine Detailansicht, der Kopf des Turms den BMS-Log (mit der Begleit-Integration).
- **Alle Werte** öffnet die gewohnte Akku-Karte mit deinem Akku-Bild daneben.
- **Ansicht** stellt das Bild um, nur auf diesem Gerät: echtes Bild, Zeichnung, Symbol oder kein Bild, Farbe der Füllung,
  Füllstand je Turm oder je Modul, Modulnummern und die Farben der Zellen.

![Steuerung in Neo 3](bilder/de/45-neo3-steuerung.png)

**Steuerung** (nur mit der Akku-Steuerung)

- **Jetzt** sagt, was der Akku tut und wer ihn steuert. **Eingreifen** startet „Aus dem Netz laden“ und „Laden & Halten“.
- **Als Nächstes** zeigt den Ladestand bisher und die Prognose für 24 Stunden, **Demnächst** sagt, was wann ansteht.
- **Automatiken** sind nach Wirkung oder nach Thema sortiert. Antippen öffnet eine Funktion.
- **Alles auf einer Seite** (unter „Werkzeuge“) zeigt die gewohnte Seite. Es sind dieselben Funktionen, Fenster und Rückfragen; nur
  **Jetzt beenden** fragt in Neo 3 noch einmal nach: innerhalb von 6 Sekunden ein zweites Mal antippen.

Neo 3 braucht dafür den eigenen Reiter „Steuerung“. Das Dashboard „BYD Akku“ und „Karte hinzufügen“ legen ihn mit der Akku-Steuerung selbst an,
in einer eigenen Konfiguration siehe [pv-karten.md](pv-karten.md). Steht die Steuerung nur unter den Zellen, findest du sie in Neo 3 unter **Alle Werte**; „Zur Steuerung“
und „Reicht“ führen dann nirgendwohin.

**Grenzen:** Neo 3 gibt es ab 1.75.0 in 12 Sprachen, davor auf Deutsch und Englisch. In jeder anderen Sprache sind die beiden Reiter
Englisch. Die Übersetzungen sind maschinell erstellt und nicht von Muttersprachlern geprüft. Geprüft ist Neo 3 in
Chrome am Computer, auch in Handybreite, noch nicht gezielt auf echten Handys, in den Apps und auf Wanddisplays. Passt dort etwas
nicht, schalte auf „Neu“ zurück. Steht dort „Neo 3 passt nicht zu der Kartenfassung …“, lade die Seite einmal ganz neu
(Strg+F5, Mac: Cmd+Shift+R).

Vorgaben für alle Geräte: [pv-karten.md](pv-karten.md#neo-3-einstellen).

## Am Handy

<img src="bilder/de/10-handy.png" width="300" alt="Handy">

Auf schmalen Bildschirmen stehen die Module untereinander; Detailansicht und BMS-Log füllen den Bildschirm.
Admins sehen unten **„⏱ Abfrage“**: Mit der Begleit-Integration (Schritt 3) wählt man dort, wie oft byd_hvs abgefragt
wird (Aus, 10–60 s) – die Einstellungen von byd_hvs bleiben dabei unverändert. Ohne sie führt der Knopf zu den Optionen
von byd_hvs.

Ab 1.36.0:

- **Erklärungen antippen:** Was am PC beim Überfahren mit der Maus erscheint, zeigt am Handy ein Tippen. Kacheln mit
  einer Erklärung tragen ein **ⓘ** (etwa „rein / raus“ und „Wirkungsgrad“, im Modul-Fenster „SOC geschätzt“). Die
  Erklärung erscheint als kleine Blase (im Bild oben) und geht beim nächsten Tippen oder nach 8 Sekunden wieder zu.
- **Reiterleiste:** Passen nicht alle Reiter auf den Bildschirm, blendet die Leiste am Rand aus, wo noch Reiter kommen.
  Wischen zeigt sie.
- **Daten-Import:** Am Handy und in der App sagt die Karte oben, dass der Import an einen PC gehört.

## Akku-Steuerung (Fronius)

![Akku-Steuerung](bilder/de/07-akku-steuerung.png)

**Kompakt:** Mit `compact: true` zeigt die Karte nur Ladestand, Status und die Modus-Knöpfe, darunter je Automatik einen
Chip mit ihrer Stufe (hervorgehoben, solange sie eingreift). Ein Chip öffnet das Fenster **„Automatiken“** mit allen
Teilen wie im Bild oben, direkt an dieser Stelle; die Regler erscheinen erst nach „Laden aus Netz“. Am Handy füllt das
Fenster den Bildschirm, das ✕ bleibt beim Scrollen oben und liegt unter der Statusleiste.

<img src="bilder/de/21-akku-steuerung-kompakt.png" width="420" alt="Akku-Steuerung kompakt">

**Prüfstand** (ab 1.26.0, vorher „Rückblick“): Oben im Fenster „Automatiken“ steht je Automatik, was sie in den letzten
Tagen getan hat – aus dem Logbuch von Home Assistant (neuer: „Aktivität“). Eine Leiste zeigt die letzten 7 Tage: eingegriffen (grün),
mit „Nur beobachten“ eingegriffen hätte (orange), Warnung (rot, z. B. „Notstromreserve ließ sich nicht setzen“) oder aus.
Daneben ein Urteil in einem Wort:

- **greift ein** – aktiv und hat eingegriffen; **bereit** – aktiv, hat aber noch nicht eingegriffen,
- **schaltet nicht** (ab 1.79.0) – steht auf „Aktiv“, aber niemand führt es aus, zum Beispiel weil die Automation fehlt oder
  aus ist oder weil 2.0 die Funktion nur beobachtet; den Grund nennt der Hinweis bei der Funktion; **teilweise** (ab 1.79.0) – bei
  Lastspitzen läuft nur eine der beiden Aufgaben „Netzladen begrenzen“ und „Spitzen kappen“,
- **entscheiden** – hätte mit „Nur beobachten“ eingegriffen, und das seit mindestens 3 Tagen: Jetzt lässt sich sagen, ob
  „Aktiv“ oder „Aus“ besser passt; **sammelt noch** – hätte eingegriffen, beobachtet aber erst kurz; **wartet** – beobachtet,
  bisher kein passender Fall,
- **prüfen** – es gab Warnungen; **aus**.

Oben steht die Zusammenfassung („3 aktiv · 2 beobachten · 1 zum Entscheiden“). Eine Zeile antippen öffnet die Funktion mit
einer Kurve: Ladestand und Notstromreserve der letzten 7 Tage, dazu Punkte, wann sie eingegriffen hat oder hätte; bei
Reserve nachführen auch die Reserve, die sie auf „Aktiv“ gesetzt hätte. Gibt es Warnungen, zeigt der Chip „Prüfstand“ sie
in Rot. Der Zeitraum folgt dem Recorder (Standard 10 Tage): `review: { days: 14 }` nur, wenn das Logbuch so lange
aufgehoben wird; `review: false` blendet den Prüfstand aus. Ohne `compact` erscheint er nur mit `review: true` oder auf
der Seite „Steuerung“.

**Warnung quittieren** (ab 1.64.0): Hat sich eine Warnung erledigt, tippe neben ihr auf **Quittieren**. Die Warnungen bis
dahin werden grau („Warnung an 1 Tag quittiert“), zählen nicht mehr fürs Urteil und färben den Chip „Prüfstand“ nicht
mehr rot; in der Leiste bleibt der Tag grau sichtbar. Kommt danach eine neue Warnung, ist sie wieder rot. **zurücknehmen**
macht es rückgängig. Gemerkt wird das in Home Assistant bei deinem Benutzer (nicht im Browser): Es gilt auf allen Geräten,
an denen du angemeldet bist, andere Benutzer sehen die Warnung weiter rot.

<img src="bilder/de/22-pruefstand.png" width="420" alt="Prüfstand im Fenster Automatiken">

**Ladestand mit Kommastelle** (ab 1.72.0 von selbst): Die Karten zeigen den Ladestand mit einer Kommastelle, wenn es
Zehntel gibt, sonst in ganzen Prozent; volle 100 % immer ohne Komma. byd_hvs meldet den Ladestand des Akkus
(`sensor.byd_state_of_charge`) nur in ganzen Prozent. Bei einem Turm kommt die Kommastelle aus dessen Sensor
(`sensor.byd_tower_1_soc_diagnosis`), die ganze Zahl davor bleibt die des Akkus. Bei mehreren Türmen bleibt es bei ganzen
Prozent. Ein eigener `soc_entity`, etwa der des Wechselrichters (Fronius, 0,1-%-Schritte), zeigt seine Zehntel selbst.
Gerechnet und geschaltet wird weiter mit dem Ladestand wie bisher; auch Verlauf und „Tag abspielen“ bleiben bei byd_hvs
in ganzen Prozent. `soc_decimals: 0` stellt überall ganze Prozent ein, `1` oder `2` immer so viele Stellen (seit 1.25.0).

### Eigene Seite „Steuerung“

![Seite Steuerung](bilder/de/33-steuerung-seite.png)

Wer viele Automatiken nutzt, bekommt mit einem eigenen Reiter mehr Übersicht (ab 1.22.0). Links stehen alle Funktionen,
nach Laden, Reserve, Zellschutz und Netz geordnet, jede mit ihrem Zustand und einem Schalter. Ein Tipp auf den Namen
öffnet rechts die Einstellungen, am Handy auf einer eigenen Seite. Dort steht auch, was die Funktion braucht, wofür sie
Platz macht und was sie bremst. Kommen sich zwei Einstellungen in die Quere, steht der Hinweis gelb in der Liste. Ganz oben
steht, was der Akku gerade tut und welche Funktion ihn steuert.

**Stellschrauben** (ab 1.26.0): Darunter stehen als Kacheln Steuermodus, Notstromreserve, Netz-Ladeleistung und Ziel am
Zähler, jeweils mit der Funktion, die sie gerade hält („Laden & Halten“, „Wechselrichter selbst“ …). Gelb heißt: von
außen umgestellt, nicht von dieser Karte.

**Fahrplan** (ab 1.26.0): Die Kurve zeigt den Ladestand der letzten 12 Stunden und die Prognose für die nächsten 24 aus
Verbrauch je Uhrzeit und Solarprognose, dazu Reserve, Sonne und die Eingriffe aus dem Prüfstand. Darunter „Demnächst“:
wann Halten oder Laden endet, der Zeitplan startet, das Vollladen fällig ist oder der Akku die Reserve erreicht. Ohne
Solarprognose zeigt die Kurve nur den Verlauf; `timeline: false` blendet den Fahrplan aus. Steht darunter „Keine Prognose:
Der Akku entlädt sich, aber …“ (ab 1.61.1) oder „Prognose geschätzt: An n der letzten 14 Tage fehlen …“ (ab 1.62.5),
fehlen in den Energie-Einstellungen Werte des Akkus (siehe „Wenn etwas nicht klappt“). Geschätzt wird aus dem Ladestand,
wenn die Akkugröße bekannt ist; das trifft den Verbrauch je Stunde meist auf wenige Hundert Watt.

- **Mit Zeitplan** (ab 1.61.0): Steht der Zeitplan auf „Aktiv“, rechnet die Kurve seine Zeitfenster der nächsten 24
  Stunden mit – laden bis zum Ziel (mit eingestellter Leistung und Höchstdauer), halten, danach weiter wie gewohnt. Sie
  sind in der Kurve hinterlegt, und „Demnächst“ nennt jedes mit Ziel und Ende. Reicht die Zeit nicht bis zum Ziel, steht
  dort, wie weit er etwa kommt; setzt der Zeitplan voraussichtlich aus, steht der Grund dabei. Auf „Beobachten“ oder ohne
  Automation schaltet er nichts und fehlt deshalb in der Kurve. Beobachtet die Akku-Steuerung von 2.0 nur (ab 1.73.0), lädt
  niemand, und gehalten wird erst am Ziel: Die Kurve fällt dann weiter, und dort steht „Zeitplan bis … (lädt derzeit nicht)“.
  Steht der Akku-Modus dabei von Hand auf „Laden aus Netz“ oder „Entladen“, setzt der Zeitplan aus, bis du ihn zurückstellst.
  Setzt er das nächste Zeitfenster voraussichtlich aus, sagt das ab 1.73.2 auch die Statuszeile beim Zeitplan. Ohne
  Prognose nennt die Karte nur Gründe, die sie auch so kennt (Akku-Modus, Laden & Halten, fälliges Vollladen).
- **Fälliges Vollladen** (ab 1.61.0): Steht es auf „Aktiv“, lädt die Kurve ab der Prüfzeit auf 100 %, auch ohne Zeitplan.
  Beginnt währenddessen ein Zeitfenster, setzt der Zeitplan aus. Macht die Sonne den Akku laut Prognose vorher voll,
  entfällt das Vollladen in der Kurve, und „Demnächst“ sagt es dazu. Ein Ausgleichs-Halten danach zeigt die Kurve nicht.
- **Laden & Halten planen:** Den Punkt ziehen oder in die Kurve tippen – höher heißt mehr laden, weiter rechts länger
  halten. Mit der Tastatur gehen auch die Pfeiltasten. Daneben steht, wie lange es dauert, wie viel aus dem Netz kommt
  und, mit Strompreis in den Energie-Einstellungen, was es etwa kostet.
- **„Plan starten“** trägt Ziel, Leistung, Höchstdauer und „Halten bis“ ein und öffnet die Rückfrage von Laden & Halten –
  gestartet wird erst dort. Planen geht nur, solange nichts lädt oder hält.
- **Akkugröße:** Wie lange das Laden dauert, rechnet die Karte mit der Nennkapazität – aus dem Sensor „Type“ von byd_hvs
  mal Module, ab 1.56.0 auch ohne „Type“ aus der Zellzahl je Modul (32 Zellen = HVS, 16 = HVM). Ist sie nicht zu
  finden, steht über der Kurve „Akkugröße unbekannt“: Die Kurve zeigt dann kein Laden, und „Plan starten“ trägt die
  größte Höchstdauer ein. Abhilfe: „Type“ bei byd_hvs unter Entitäten einschalten oder `capacity_kwh` eintragen.

<img src="bilder/de/34-fahrplan.png" width="420" alt="Fahrplan mit geplantem Laden & Halten">

- **Schalter:** Steht eine Funktion auf „Aus“ oder „Beobachten“, öffnet ein Tipp erst die Rückfrage für „Aktiv“. Steht sie
  auf „Aktiv“, schaltet ein Tipp sofort aus. Alle drei Stufen gibt es auch in den Einstellungen der Funktion.
- **Letzte Eingriffe** je Funktion und der **Prüfstand** kommen aus dem Logbuch (neuer: „Aktivität“). Admins finden je Funktion einen Link zur
  Automation.
- **Am Handy** (ab 1.26.0): In der Ansicht einer Funktion wechselt Wischen nach links oder rechts zur nächsten Funktion.
  Die Feineinstellungen öffnen sich als Blatt von unten. Wichtige Knöpfe vibrieren kurz (in der Home-Assistant-App).
- **Aus Meldungen springen:** Meldungen mit Link öffnen die Seite gleich bei der richtigen Funktion (Adresse mit
  `?aks=full`, `?aks=hold`, `?aks=rev` …).
- **Vollladen nachts oder tagsüber** (ab 1.38.0): Im Abschnitt „Vollladen“ stellt der Schalter „Nachts / Tagsüber“ die
  Prüfzeit auf 01:00 bzw. auf 30 Minuten nach dem Ende der Kalibrierhilfe (Standard 10:30). Daneben steht die Uhrzeit.
  Netzladen am Tag ist an keiner Anlage getestet: beim ersten Mal dabei sein.
- **Eigene Uhrzeit, ab 1 Tag** (ab 1.70.0): Die Uhrzeit neben „Nachts / Tagsüber“ ist ein Feld – dort jede Uhrzeit
  eintragen; der passende Knopf leuchtet mit (20–6 Uhr „Nachts“). „Spätestens alle … Tage“ geht ab 1 Tag; unter 7 Tagen
  steht ein Hinweis (im Winter oft Netzladen auf 100 %). Steht der Helfer „Akku Vollladen alle“ noch auf 7–60, bietet die
  Karte Admins **„Ab 1 Tag erlauben“** an (nur bei Helfern aus der Oberfläche; bei YAML-Helfern dort `min: 1` eintragen).
  Hat der Wächter selbst voll geladen, zählen die Tage ab dem Start dieser Ladung – „alle 1 Tag“ lädt also jeden Tag zur
  Prüfzeit. Die neue Zählung kommt mit **Blueprints aktualisieren** (Vollladen-Wächter; ab 1.70.1 auch Zeitplan,
  Winter-Schonung und Ausgleichs-Halten, die seinetwegen aussetzen).
  Hast du die Prüfzeit in der Automation eingestellt statt in der Karte, zeigt die Karte ab 1.73.0 Admins diese Zeit (vorher
  01:00). Mit 2.0 ist es die Zeit aus dessen Dialog, sobald 2.0 sie mitschickt. Was in der Karte eingestellt ist, geht vor.
- **Nach einem Fehlversuch** (ab 1.71.1): Wurde der Akku beim letzten Versuch des Wächters nicht voll, lädt er erst nach
  „Neuer Versuch“ (Feineinstellungen, Standard 3 Tage) wieder. Die Zeile sagt dann „neuer Versuch am … um …“, und Zeitplan,
  Winter-Schonung, Ausgleichs-Halten und die Kurve rechnen erst ab dann mit dem Vollladen (mit **Blueprints aktualisieren**).
  Den Wert am besten in den Feineinstellungen der Karte ändern, nicht nur in der Automation des Wächters – dann rechnen alle
  mit demselben. Mit 2.0 (ab 1.71.2 und 2.0.0b15) nimmt die Karte ohne Feineinstellung den Wert aus dem 2.0-Dialog „Vollladen“ –
  ab 1.71.4 erst, wenn die alte Automation aus ist.
- **Vollladen aussetzen** (ab 1.26.0): Im Abschnitt „Vollladen“ setzt „Nächste Ladung aussetzen“ die nächste Prüfzeit aus,
  „Doch nicht aussetzen“ nimmt das zurück. Auf „Aktiv“ kündigt der Wächter das Laden vorher an; mit den Knöpfen in
  Meldungen geht „Heute nicht“ direkt aus der Meldung ([Fronius-Anleitung](../fronius-gen24/README.md#was-die-blueprints-tun)).
- **Winter-Schonung** (ab 1.26.0) steht unter „Zellschutz“: Liegt der Akku fast leer und die tiefste Zelle viele Stunden
  unter der Schwelle, lädt sie kurz auf 10 % und hält. Der Status sagt, seit wann die Zelle tief liegt und wann sie laden
  würde. Steht nach dem Anlegen auf „Aus“; erst „Nur beobachten“, „Aktiv“ nach Rücksprache mit dem Hersteller.
- **Ausgleichs-Halten** (ab 1.42.0) steht unter „Zellschutz“: Für einen Turm, in dem ein Modul der Ladung hinterherhinkt,
  lädt es einmal auf 80 %, senkt auf 70 % und hält dort bis zum nächsten Mittag, damit das BMS in Ruhe ausgleicht. Der
  Status sagt, in welchem Abschnitt es steht und wie der letzte Durchgang endete. Nach einem Durchgang steht es wieder
  auf „Nur beobachten“. Steht nach dem Anlegen auf „Aus“; erst einige Tage „Nur beobachten“. Ab 1.76.0 steht das Ziel zum
  Halten („Fenster“) in den Feineinstellungen, in ganzen Prozent und mindestens 5 % unter dem oberen Ziel. Im Zweifel etwas
  höher wählen: Liegt es zu tief, gleicht das BMS gar nicht mehr aus. Ist schon gesenkt, gilt eine Änderung erst beim nächsten
  Durchgang. Ausgleichs-Halten, Laden & Halten und Akku-Steuerung brauchen denselben Ladestand-Sensor; mit den Vorgaben ist das so.
  Haben Ausgleichs-Halten und Laden & Halten verschiedene, weist die Karte darauf hin (ab 1.79.0 auch ohne „Ziel selbst suchen“): Schon
  1 Punkt Unterschied kann genügen, und der Akku kommt nicht ins Fenster oder der Durchgang bricht ab. Hat nur die Akku-Steuerung einen
  anderen als Laden & Halten, kommt dort ein Hinweis, solange beide 3 Punkte oder mehr auseinanderliegen (ab 1.79.0).
  **Ziel selbst suchen (experimentell, ab 1.77.0):** Mit diesem Schalter in den Feineinstellungen vergleicht die Automation beim
  Entladen die Module. Liegt eines 3 Minuten lang mindestens 15 mV unter den anderen seines Turms, hält sie an, sobald der angezeigte
  Ladestand das nächste Mal fällt. Bleibt die Anzeige stehen, hält sie nicht an. Vorgabe aus. Zuerst mit „Nur beobachten“ laufen
  lassen: Entlädt der Akku von selbst durch 80 bis 65 %, steht im Logbuch, wo sie angehalten hätte. Sind die Zellwerte nicht lesbar
  oder schaltest du die Suche mitten im Durchgang aus, gilt ein festes Ziel. Hat der Akku zwischendurch geladen, hält er dann
  tiefer: bis 67 % entladen, auf 77 % geladen – er hält bei 66 statt 70 %. Der Mehrertrag ist nur gerechnet, die Grenzen stammen
  von einer Anlage ([Einzelheiten](../fronius-gen24/README.md)).
- **C-Rate:** Hinter jeder Lade- und Entladeleistung des Akkus steht sie in Klammern, z. B. „2,5 kW (0,20 C)“, bezogen auf die
  Nennkapazität. Seit 1.75.1 auch in den Feineinstellungen, bei der Lade-Grenze, in den Statuszeilen und im Fahrplan. Gilt eine
  Leistung je Turm, gilt die C-Rate für einen Turm. Werte am Netzanschluss (Lastspitzen, Einspeisen, Eigenverbrauch) haben
  keine. Ausblenden mit `c_rate: false`.
- **Feineinstellungen** (ab 1.23.0, für Admins): Unter den Einstellungen einer Funktion klappt „Feineinstellungen“ die
  Werte auf, die sonst nur in der Automation stehen, etwa Prüfzeit und Abbruch des Vollladens, die Stufen des Sanften
  Netzladens oder das Zeitfenster der Kalibrierhilfe. Ein geänderter Wert gilt statt der Eingabe in der Automation;
  „Werte der Automation verwenden“ nimmt die Änderungen zurück. Dafür braucht es die Blueprints ab 1.23.0 und je
  Automation einen Text-Helfer „Akku … Werte“ (Höchstlänge 120, siehe
  [Fronius-Anleitung](../fronius-gen24/README.md#einbau), Schritt 4). Fehlt etwas, steht dort, was.
  Mit der Integration „BYD HVS/HVM Manager“ (2.0) und ohne alte Automation gibt es hier keine Regler: Die Werte stehen im
  Dialog von 2.0 (Einstellungen → Geräte & Dienste → BYD HVS/HVM Manager → Konfigurieren), ab 1.71.3 sagt das der Hinweis.
  Stehen im Helfer noch Werte, die du früher in der Karte geändert hast, nennt er sie – sie gehen in 2.0 vor.
  Ausnahme: Fenster und „Ziel selbst suchen“ des Ausgleichs-Haltens liest 2.0 bis 2.0.0b20 nicht von dort.
  Eine ausgeschaltete alte Automation zählt dabei wie keine: beim Ausgleichs-Halten ab 1.77.0, bei jeder anderen Funktion, die
  2.0 ausführt, ab 1.79.0.
- **Keine Automation** (ab 1.40.0, für Admins): Die Stufe einer Funktion („Nur beobachten“, „Aktiv“) schaltet nur
  zusammen mit ihrer Automation. Gibt es keine Automation aus dem Blueprint der Funktion, steht statt „bereit“ gelb
  **„Keine Automation – schaltet nichts“**, dazu ein Hinweis mit dem Weg zum Anlegen (Einstellungen → Automationen &
  Szenen → Blueprints). Ebenso, wenn die Automation aus oder nicht verfügbar ist. Eine selbst geschriebene oder
  übernommene Automation am Stufen-Helfer zählt auch. In der Kompaktansicht zeigt der Chip „⚠ Keine Automation“. Fehlt bei
  den Lastspitzen nur die Automation für „Spitzen kappen“, steht dort ab 1.71.3 **„Spitzen kappen: Automation fehlt“**.
  Läuft umgekehrt nur „Spitzen kappen“ und „Netzladen begrenzen“ ist aus, steht dort ab 1.79.5 **„Monatsspitzen nicht gezählt“**. Auf
  „Aus“ und ohne Admin-Recht bleibt alles wie bisher. Ab 1.44.0 ebenso, wenn zwei oder mehr Automationen aus dem
  Blueprint der Funktion am selben Stufen-Helfer eingeschaltet sind: **„Mehrere Automationen an – schalten doppelt“**,
  der Hinweis nennt sie (eine ausschalten oder löschen). Ab 1.53.0 mit der Integration „BYD HVS/HVM Manager“ (2.0):
  Dort steuert 2.0 selbst, die alte Automation soll aus sein – „Keine Automation“ ist dann kein Fehler. Die Karte fragt
  2.0, was es je Funktion tut, und meldet nur, was nicht passt: **„In 2.0 aus – schaltet nichts“**, **„2.0 beobachtet
  nur – alte Automation an“** (die alte ausschalten), **„2.0 auf Beobachten – schaltet nicht“** (Karte „Aktiv“, Menü von
  2.0 „Beobachten“), „2.0 nicht bereit“ (eine nötige Entität fehlt), „2.0 nicht geladen“ und „2.0 liest anderen
  Helfer“. Der Hinweis nennt den Weg (Einstellungen → Geräte & Dienste → BYD HVS/HVM Manager → Konfigurieren).
  Antwortet 2.0 nicht (ältere Fassung), meldet die Karte unter 2.0 nur „Mehrere Automationen an“. Ab 1.53.0 meldet
  die Karte nichts davon, solange HA noch startet (Automationen und Integrationen laden dann noch). Die Zeile
  „Einrichtung: Die Automation fehlt …“ gibt es mit 2.0 ab 1.53.1 nicht mehr.
  **Beim Umzug auf 2.0** (ab 1.71.4): Steht das Menü von 2.0 auf „Nur beobachten“ und ist die alte Automation noch an,
  steuert sie weiter wie unter 1.x. Statuszeile und Fahrplan bleiben dann normal; in der Detailansicht der Funktion steht grau
  **„Alte Automation steuert, 2.0 beobachtet“** mit den Schritten zum Umstellen. Erst wenn du die alte ausschaltest und 2.0
  noch beobachtet, kommt „2.0 auf Beobachten – schaltet nicht“.
  **Akku-Steuerung in 2.0 auf „Nur beobachten“** (ab 1.73.0): Steht der Akku-Modus dann auf „Laden aus Netz“ oder „Entladen“,
  bekommt der Wechselrichter keinen Befehl. Die Karte sagt das: oben „Würde aus dem Netz auf 90 % laden“, in den Kacheln „nur
  beobachtet“, und der Fahrplan rechnet nicht damit. Ist noch die alte oder eine eigene Automation am Akku-Modus an, bleibt die
  Anzeige wie gewohnt. Von selbst endet der Modus nicht – „Jetzt beenden“ stellt ihn zurück. Ist die
  Akku-Steuerung in 2.0 aus und bedient auch keine Automation den Akku-Modus, steht dort „schaltet nicht“. Ist dabei ein Vollladen
  fällig, steht „Vollladen fällig (lädt derzeit nicht)“ statt einer Uhrzeit.
  **„Der Wechselrichter lädt weiter aus dem Netz“** (ab 1.73.0): Die alte Automation wurde mitten im Laden ausgeschaltet, und 2.0
  beobachtet nur. Dann beendet das Laden niemand, auch nicht am Ziel. „Zurücksetzen“ stellt den Akku-Modus und den Wechselrichter
  auf Automatik. Am besten schaltest du die alte Automation nur aus, wenn der Akku-Modus auf „Automatik“ steht.
  **Mehrere Wechselrichter** (ab 1.73.1): Ohne `script.reset_charging` stellt „Zurücksetzen“ nur um, wenn es genau einen
  Speicher-Steuermodus gibt. Sonst sagt die Karte, dass du ihn am richtigen Wechselrichter von Hand auf „auto“ stellen sollst. Auch
  die Warnung kommt dann nur mit den Register-Sensoren in der Kartenkonfiguration (`storctl_entity`, `outwrte_entity`, `inwrte_entity`).
  Ab Akku-Steuerung 0.64.0 und 2.0.0b26 nimmt die Karte den Steuermodus, der im Dialog „Akku-Steuerung“ von 2.0 eingetragen ist, auch
  bei mehreren Wechselrichtern. Steht dort auch ein Skript, stellt sie zuerst auf „auto“ und startet es 3 Sekunden später, wie 2.0
  selbst. `reset_script` in der Karte hat Vorrang. Fehlt der eingetragene Steuermodus, stellt die Karte keinen anderen um.
  Ab 1.58.0 (Akku-Steuerung 0.46.0) nimmt die Karte unter 2.0 für jede Funktion **die Helfer, die 2.0 liest** – 2.0
  meldet, wo eine Rolle von der Vorgabe abweicht (z. B. eigener Helfer für die Ladeleistung). Das gilt auch gegen die
  Angaben in der Kartenkonfiguration; nur „false“ (Funktion aus) bleibt. Das betrifft die Helfer und die tiefste/höchste
  Zellspannung – eigene Angaben für andere Sensoren (Ladestand, Zelle Nr., letzte Kalibrierung) bleiben. Zeigen in 2.0 mehrere Rollen mit derselben
  Vorgabe auf verschiedene Helfer, nimmt die Karte die Vorgabe und meldet **„2.0 liest hier mehrere Helfer“**. Die
  Meldung gibt es nur für Admins: Für andere Benutzer gilt die Kartenkonfiguration (ab Werk ist die Karte für sie ohnehin
  nur lesend, `admin_only`). Tiefste und höchste Zellspannung und die letzte Kalibrierung findet die Karte unter 2.0
  auch über die Sensoren der Integration.
  Ab 1.69.0 (Akku-Steuerung 0.53.0) mit einem **anderen Wechselrichter in 2.0** (SMA, Kostal, Sungrow): Fehlt einer
  Funktion eine Entität, die nur ein Fronius hat (z. B. die Notstromreserve für Laden & Halten, Zeitplan, Reserve
  nachführen, Entlade-Bremse, Winter-Schonung, Ausgleichs-Halten; die PV-Grenze der Lade-Bremse), zeigt die Karte
  **„Mit SMA nicht möglich – schaltet nichts“** statt „2.0 nicht bereit“ – auf „Aus“ grau zur Auskunft, sonst orange mit
  Hinweis (Stufe am besten auf „Aus“). Laden & Halten zeigt dann „Mit SMA nicht möglich – 2.0 schaltet Laden & Halten
  nicht“ statt „Notstromreserve nicht gefunden (fronius_modbus …)“. Beobachtet 2.0 eine Funktion mit diesem
  Wechselrichter vorerst nur: **„Mit SMA nur beobachten – schaltet nicht“**. Mit Sungrow ohne Speicher-Steuermodus
  schaltet keine Funktion, dazu der Hinweis, dass die Modus-Knöpfe nichts schalten. Den Namen des Wechselrichters nennt
  2.0 selbst.
  Ab 1.75.0 (Akku-Steuerung 0.59.0): Kann deine 2.0 einen **Kostal oder SMA** von Hand steuern, sagt die Karte, wenn 2.0
  „Laden aus Netz“ oder „Entladen“ gerade nicht annimmt, und zeigt den Grund aus 2.0. Er steht oben und bei „Laden aus
  Netz“, wenn die Steuerung gesperrt ist (z. B. nach „SMA-Steuerung sofort beenden“) oder wenn 2.0 nicht mehr steuern
  darf, obwohl die Akku-Steuerung dort auf „Aktiv“ steht (z. B. nach einem Firmware-Update des Wechselrichters; das sehen
  nur Admins). Ist nur einer der beiden Befehle nicht erlaubt, steht es grau bei „Laden aus Netz“. Die Rückfrage vor dem
  Starten nennt den Grund immer. Er kommt in der Sprache von Home Assistant.
- **Handbetrieb** (ab 1.56.0, für Admins): Kasten über „Alles zurücksetzen“ mit „1 h“, „4 h“ und „Beenden“. So lange
  stellt die Automation Akku-Steuerung den Speicher-Steuermodus und die Netz-Lade-/Entladeleistung nicht zurück, auch
  wenn sie nicht zum Akku-Modus passen – zum Probieren von Hand, z. B. direkt in fronius_modbus. Sonst prüft sie alle
  5 Minuten und stellt zurück. Der Handbetrieb endet von selbst. **Andere Automationen laufen weiter** (Laden & Halten,
  Zeitplan, Bremsen, Lade-Grenze …); der Kasten nennt, was gerade läuft oder auf „Aktiv“ steht. Oben in „Was gerade
  passiert“ steht „Handbetrieb bis 16:00 – …“ mit „Beenden“. Braucht den Helfer „Akku Handbetrieb bis“ („Helfer
  anlegen“) und den Blueprint Akku-Steuerung ab 1.56.0 („Blueprints aktualisieren“; mit einem älteren sagt der Kasten
  das und sperrt die Knöpfe). „Alles zurücksetzen“ beendet ihn. `manual_entity: false` blendet ihn aus. **Mit 2.0**
  (ab 1.57.0): Der Kasten erscheint, sobald 2.0 meldet, welchen Helfer es liest (dann setzt die Karte genau diesen;
  ein eigener `manual_entity` gilt dort nicht, `manual_entity: false` blendet ihn auch dort aus); ältere Fassungen von 2.0 können keinen Handbetrieb, dann bleibt der Kasten weg.
- **Alles zurücksetzen** (ab 1.45.0, für Admins): Ganz unten auf der Seite. Der Knopf beendet, was gerade läuft (Laden
  aus Netz, Laden & Halten, Einspeisen …), stellt jede Funktion auf „Aktiv“ auf „Aus“ und den Wechselrichter zurück auf
  Automatik. Die **Lade-Bremse, die Lade-Grenze und die Entlade-Bremse bleiben**, wie sie sind (Zellschutz); greift eine
  gerade ein, bleibt das so. „Nur beobachten“ bleibt auch. Die Rückfrage vorher zeigt, was beendet und umgestellt wird. Danach räumt jede
  Funktion selbst auf, wie beim Schalten auf „Aus“: Die Notstromreserve kommt auf den Wert von vorher, nie auf einen
  festen Wert. Das dauert bis zu 5 Minuten; die Seite zeigt, worauf sie noch wartet. Dann kontrolliert die Karte den
  Wechselrichter. Hängt er noch, stellt sie Steuermodus und Eigenverbrauch selbst auf Automatik und ruft das
  Rücksetz-Skript auf, falls es eines gibt (`reset_script`, sonst `script.reset_charging`), solange keine Bremse
  eingreift. Bei mehreren Wechselrichtern stellt sie den Steuermodus nicht selbst um (ab 1.73.1): Mit Skript ruft sie nur das
  auf, ohne Skript sagt sie, dass du ihn von Hand auf „auto“ stellen sollst. Die Endkontrolle läuft nur, solange die Seite offen ist (auch nach Neuladen).
  Ab 1.79.0 verfällt sie nach 10 Minuten, etwa wenn das Handy dabei gesperrt war; dann bitte selbst nachsehen. Lässt sich eine Stufe nicht
  umstellen, versucht es die Karte noch einmal und nennt sie sonst unter „nicht alles zurückgesetzt“. Steht dort „Sperre von
  Laden & Halten“ oder „Kalibrierhilfe“, folgt der Wechselrichter gerade nicht oder ist nicht lesbar: Die Automation versucht es
  weiter, sieh nach ein paar Minuten nach dem Steuermodus. Steht er dann immer noch auf der Sperre, etwa weil es die
  Automation nicht mehr gibt, drück noch einmal „Alles zurücksetzen“. Oder stell den Steuermodus von Hand auf „auto“ und schalte danach
  den Helfer aus: „Akku Ladesperre Eingriff“, „Akku Halten Entladesperre Eingriff“ oder „Akku Kalibrierhilfe Eingriff“. Gibt es den
  Steuermodus selbst nicht mehr, schalte nur den Helfer aus. Was du während des Zurücksetzens wieder einschaltest oder neu startest,
  bleibt (ab 1.80.0): Die Karte wartet nicht darauf, beendet es nicht und nennt es am Ende („… greift gerade ein – das bleibt so“).
  „Laden aus Netz“ und Laden & Halten gelten als neu gestartet, wenn sie davor mindestens 10 Sekunden aus waren. Das Ergebnis steht
  30 Minuten lang da, auch nach Neuladen der Seite. Im Logbuch der Akku-Steuerung
  stehen der Start mit den Stufen von vorher und das Ergebnis. Bei Notstrom ist der Knopf gesperrt. Feineinstellungen,
  Zeitplan-Zeiten, Schieberegler und die Automationen selbst bleiben unberührt. `reset_all: false` blendet den Knopf aus;
  ab 1.46.1 fehlte er, wenn die Integration „BYD HVS/HVM Manager“ (2.0) eingerichtet ist. **Mit 2.0** (ab 1.67.0):
  Der Knopf ist wieder da, sobald 2.0 selbst zurücksetzen kann (2.0 hat dann am Gerät den Knopf „Alles zurücksetzen“;
  ältere Fassungen von 2.0 können das nicht, dann bleibt er weg). Er startet den Ablauf von 2.0 – gleiche Regeln, aber
  in Home Assistant: Die Endkontrolle läuft auch bei geschlossener Seite, 2.0 schreibt das Logbuch und schaltet auch
  „Netzladen nach Strompreis“ ab. Den Wechselrichter stellt 2.0 nur über seine Akku-Steuerung zurück, wenn die auf
  „Aktiv“ steht. Die Karte zeigt den Stand von 2.0, auch wenn der Ablauf am Gerät gestartet wurde. Nur für Admins.
- **Kapazität messen** (ab 1.63.0, für Admins): unter „Alles zurücksetzen“. Stellt für einen Test voll → leer → voll die
  störenden Funktionen auf „Beobachten“, zeigt die Schritte und stellt danach zurück; Einzelheiten unter
  [Kapazität messen](#kapazität-messen-test-von-hand).
- Der Reiter „Akku“ zeigt dann unten nur noch, was gerade passiert. Seine Knöpfe und der Knopf „Steuerung“ oben führen
  auf die neue Seite.

Einbauen in der [neuen Ansicht](#alles-in-einer-ansicht-neu--klassisch) mit eigenen Reitern (alle Einstellungen in
[pv-karten.md](pv-karten.md#alles-in-einer-ansicht-neu--klassisch)): Der Reiter „Akku“ behält seine Einstellungen unter
`control`, dahinter kommt eine Zeile für die neue Seite.

```yaml
  - card:
      type: custom:akku-neo-card
      control: { … }               # wie bisher
  - card:
      type: custom:akku-steuerung-neo-card
```

Ohne die neue Ansicht zeigt `layout: page` in der `akku-steuerung-card` dieselbe Seite als eigene Karte.

**Laden aus dem Netz**

1. Leistung, Ziel-Ladestand (ab 1.76.0 in ganzen Prozent) und „Höchstens“ (Stunden) einstellen.
2. **„Laden aus Netz“** antippen → die Karte zeigt, was passiert („Aus dem Netz laden mit 2,0 kW bis 90 %,
   spätestens nach 4 h …“) → **Starten**.
3. Die Automation stellt bei Erreichen des Ziels oder nach der Höchstdauer selbst auf **Automatik** zurück.
   Sie prüft dabei, ob der Wechselrichter den Befehl wirklich übernommen hat (Steuermodus und Leistung), wiederholt
   ihn notfalls und vergleicht alle 5 Minuten Akku-Modus, Steuermodus und Leistung – bleibt der Wechselrichter einmal
   hängen oder steht er auf 0 W, stellt sie ihn richtig und meldet das. „Jetzt beenden“ bricht ab. Die Zeile „Wechselrichter: …“ zeigt, was der Wechselrichter wirklich tut, mit
   geschätzter Uhrzeit („voll ~18:40“). Ist bei „Automatik“ das Entladen seit 6 Stunden gesperrt, ohne dass Laden & Halten oder das
   Spitzenkappen dahintersteht, meldet die Automation das einmal (ab Paket 1.79.5). Lösen musst du die Sperre selbst: „Zurücksetzen“.

**Reicht der Akku heute Nacht?** Beim Entladen steht in derselben Zeile, wie lange der Akku reicht. Ab Karte 0.13.1
rechnet sie dafür mit dem Verbrauch je Uhrzeit der letzten 14 Tage und der Solarprognose der Energie-Einstellungen:
„reicht bis ~05:10“ (dann ist die Reserve erreicht) oder „reicht bis zur Sonne (~08:40, noch 12 %)“. Ohne Solarprognose
rechnet sie wie bisher mit der jetzigen Leistung; ebenso, wenn in den Energie-Einstellungen Werte des Akkus fehlen (ab
1.61.1).

**Laden & Halten** – z. B. wenn der Netzbetreiber eine Abschaltung ankündigt

![Laden & Halten starten](bilder/de/08-laden-halten-starten.png)

1. Ziel-Ladestand einstellen (oben) und **„Halten bis“** wählen – Tag, Monat, Jahr und Uhrzeit eintippen oder Schnellwahl
   +6/+12/+24 h.
2. **„Starten …“** → Text prüfen → **Starten**.
3. Liegt der Akku unter dem Ziel, wird zuerst aus dem Netz geladen, dann **hält** der Wechselrichter den Stand
   (Notstromreserve). Die Karte zeigt „lädt auf 90 % · hält danach bis …“ bzw. „hält 90 % bis …“, oben steht
   „Halten“.
4. Zur eingestellten Zeit, mit **„Beenden“** oder bei einem erkannten Stromausfall wird die alte Notstromreserve
   wiederhergestellt. Der Wechselrichter entlädt danach erst nach ein paar Minuten wieder.
5. **Bei Stromausfall** gibt der Wechselrichter den Akku selbst frei – auch ohne Home Assistant.
6. Wurde Laden & Halten aus „Modul nachrüsten“ gestartet, steht zusätzlich „Laden gesperrt (Modul nachrüsten)“ da –
   dann gibt der Wechselrichter bei Stromausfall nur das Entladen frei (siehe
   [Modul nachrüsten](#modul-nachrüsten-oder-tauschen)).
7. Jede Nacht zur selben Uhrzeit (günstiger Nachtstrom): siehe „Zeitplan“.

> Während des Ladens aus dem Netz greift die Lade-Bremse nicht – für ein Ziel von 100 % lieber eine kleine Leistung
> wählen oder „Sanftes Netzladen“ einrichten.

> **Ziel über 95 %:** Ab Paket 1.30.0 wird bis zum Ziel geladen, gehalten wird aber bei höchstens 95 %. Mehr hat ein
> GEN24 als Notstromreserve nicht angenommen, und dann wurde gar nicht gehalten. Die Grenze heißt „Höchste
> Notstromreserve“ und steht in den Feineinstellungen von Laden & Halten. Die Karte weist darauf hin, auch beim
> Zeitfenster im Zeitplan. Dafür den Blueprint „Laden & Halten“ neu importieren – die Karte kommt von selbst, der
> Blueprint nicht.
> **Doch bei 100 % halten (ab Paket 1.78.0):** Liegt das Ziel über dieser Grenze, fragt die Karte beim Start. „Entladen sperren,
> 100 % halten“ gilt nur für diesen einen Lauf: Der Akku gibt dann nichts ab und wird auch nicht aus dem Netz nachgeladen,
> ohne Sonne sinkt der Ladestand langsam. Ob der Wechselrichter ihn bei Stromausfall trotzdem freigibt, ist nicht getestet. „Mit Reserve starten“ hält wie bisher
> bei höchstens 95 %. Gefragt werden nur Administratoren. Braucht den Blueprint „Laden & Halten“ ab Paket 1.78.0.

<img src="bilder/de/46-halten-bei-100.png" width="420" alt="Rückfrage beim Start mit Ziel 100 %: Entladen sperren oder mit Reserve starten">

> **Wahlweise: Halten über Entladesperre** (ab Paket 1.33.0, Vorgabe aus): In den Feineinstellungen von Laden & Halten
> lässt sich „Halten über Entladesperre (Modbus)“ einschalten. Dann sperrt die Automation das Entladen über
> fronius_modbus, statt die Notstromreserve anzuheben. Das geht auch über 95 %; gehalten wird der Stand, der gerade da
> ist, Laden bleibt frei. Die Karte zeigt „hält bei … % · Entladen gesperrt, Laden bleibt frei“, die Kachel
> „Steuermodus“ „Entladen gesperrt“ (ab Karte 0.38.5 auch ohne die optionalen Register-Sensoren). **Achtung:** Punkt 5
> gilt dann nicht – ob der Wechselrichter den Akku bei Stromausfall trotz Sperre freigibt, ist nicht getestet, und
> ohne Home Assistant löst sie niemand. Für angekündigte Abschaltungen deshalb weiter die Notstromreserve nehmen.
> Braucht den Blueprint „Laden & Halten“ ab Paket 1.33.0 und den neuen Helfer (die Karte bietet „Helfer anlegen“ an).
> Ab Paket 1.38.0 setzt die Akku-Steuerung die Sperre am Ende des Ladens gleich selbst – der Akku entlädt dazwischen
> nicht mehr kurz (dafür „Blueprints aktualisieren“). Greift die Lade-Bremse ein, ist die Sperre so lange aufgehoben;
> ab Paket 1.47.1 setzt Laden & Halten sie 10 Sekunden nach dem Lösen der Bremse wieder, vorher erst bei der nächsten
> 5-Minuten-Prüfung. Einzelheiten in der [Fronius-Anleitung](../fronius-gen24/README.md).

<img src="bilder/de/38-halten-entladesperre.png" width="420" alt="Laden & Halten hält über die Entladesperre, darunter die Feineinstellung">

**Zeitplan** – Laden & Halten zu festen Uhrzeiten

<img src="bilder/de/29-zeitplan.png" width="420" alt="Zeitplan">

1. **„Zeit hinzufügen“** → Beginn, Ende und Wochentage wählen, dazu **„Laden und halten“** mit Ziel oder **„Nur halten“** →
   **Übernehmen**. Eine Zeile antippen ändert sie, der Schalter daneben setzt sie aus.
2. Zuerst Stufe **Beobachten**: Im Logbuch (neuer: „Aktivität“) steht jede Nacht, was der Zeitplan tun würde. Passt das, auf **Aktiv** stellen.
3. Zur eingestellten Zeit startet Laden & Halten von selbst und endet auch so. Die Leistung kommt aus der Akku-Steuerung, das
   Ziel steht danach wieder wie vorher.
4. Läuft gerade etwas anderes (Akku-Modus nicht „Automatik“, Laden & Halten von Hand, Vollladen fällig), setzt der Zeitplan
   dieses Mal aus; die Karte nennt den Grund.

> Aus dem Netz laden lohnt sich nur, wenn der Strom dann deutlich billiger ist (mindestens etwa 15 %). Einzelheiten und Grenzen
> in der [Fronius-Anleitung](../fronius-gen24/README.md#was-die-blueprints-tun).

**Eigenverbrauch** – nur mit zweitem Speicher sinnvoll

<img src="bilder/de/30-eigenverbrauch.png" width="420" alt="Eigenverbrauch">

- **Automatisch:** Der Wechselrichter regelt auf 0 W am Einspeisezähler. **Eigener Zielwert:** Er hält dauernd 0 bis 200 W
  Einspeisung, nachts auch aus dem Akku. Das hilft, wenn ein zweiter Speicher ebenfalls auf 0 W regelt und beide gegeneinander
  arbeiten.
- Braucht fronius_modbus mit Web-Zugang, aber keine Automation. Nach dem ersten Umstellen am Zähler prüfen, dass wirklich
  eingespeist wird, und nicht umstellen, während aus dem Netz geladen wird ([Einzelheiten](../fronius-gen24/README.md#eigenverbrauch-eigener-zielwert-am-einspeisezähler)).

**Lastspitzen** – wenn der Netzbetreiber die höchste Viertelstunde im Monat verrechnet

<img src="bilder/de/31-lastspitzen.png" width="420" alt="Lastspitzen">

1. Oben steht die **höchste Viertelstunde** dieses Monats, darunter je Monat ein Balken. Gezählt wird immer, auch bei „Aus“.
2. **Netzladen begrenzen:** Lädt der Akku aus dem Netz, bleiben Haus und Akku zusammen unter der **Obergrenze**. Das Laden dauert
   dann länger.
3. **Spitzen kappen:** Wird der Akku leer, kommt vorher wenig Strom gleichmäßig aus dem Netz. So behält der Akku Vorrat für große
   Verbraucher. Je leerer der Akku, desto mehr Netzbezug; die Stufen und Monate stellst du darunter ein.
   Das braucht eine **eigene Automation** aus `fronius_akku_netzziel.yaml` („Spitzen kappen und Einspeisen“), zusätzlich zu der
   aus `fronius_akku_lastspitzen.yaml`. Fehlt sie, steht hier „Spitzen kappen: Automation fehlt“.
   Fehlt die andere und „Netzladen begrenzen“ ist aus, steht hier „Monatsspitzen nicht gezählt“; gekappt wird trotzdem.
4. Zuerst Stufe **Beobachten**, nach ein paar Tagen im Logbuch (neuer: „Aktivität“) nachsehen, dann **Aktiv**. Ohne Leistungspreis bringt das Kappen
   nichts, es kostet etwas mehr Strom.
5. **Spitzen kappen ohne Web-Zugang (experimentell, ab 1.79.0):** Unter dem **Vorrat** entlädt der Akku nur noch für Spitzen über der
   Obergrenze. Das braucht eine eigene Automation aus `fronius_akku_spitzen_modbus.yaml` und bringt null bis wenige Euro im Jahr. An
   keinem Wechselrichter getestet, nicht mit Notstrom verwenden. Fällt Home Assistant aus, bleibt der Akku gesperrt. Mehr dazu in der
   [Fronius-Datei](../fronius-gen24/README.md) unter „Lastspitzen“.
   **Mit 2.0** (ab 2.0.0b26, Akku-Steuerung 0.64.0) brauchst du die Automation nicht: Schalter und Vorrat stehen im Dialog von 2.0 unter
   „Spitzen kappen ohne Web-Zugang“, die Karte zeigt sie nur an. Obergrenze und Monate stellst du weiter in der Karte ein. **Achtung:** Die
   Stufe in der Karte gilt auch dafür. Steht sie auf „Aktiv“ und die Funktion in 2.0 ebenfalls, sperrt 2.0 das Entladen wirklich. Fehlt
   der Helfer dafür, bietet die Karte ihn hier zum Anlegen an; ohne ihn lässt sich die Funktion in 2.0 nicht einschalten.

**Einspeisen** – zu festen Zeiten aus dem Akku ins Netz

<img src="bilder/de/32-einspeisen.png" width="420" alt="Einspeisen">

1. **Beginn** und **Ende** wählen, dazu die **Leistung** und den **Ladestand**, bei dem Schluss ist.
2. Die **Monate** antippen, in denen eingespeist werden soll (Standard Mai bis August).
3. Zuerst **Beobachten**, dann **Aktiv**. Bei einem festen Einspeisetarif bringt das kein Geld.

> Beide Teile setzen aus, solange Laden & Halten oder eine andere Automatik läuft. Steht unter „Eigenverbrauch“ schon ein eigener
> Zielwert, warten sie ebenfalls und melden das nach 10 Minuten einmal (ab Paket 1.79.5). Fällt Home Assistant aus, bleibt der eingestellte
> Wert im Wechselrichter stehen; zurück geht es unter „Eigenverbrauch“ mit „Automatisch“. Das Einspeisen und das Abfangen einer
> Spitze liefen noch an keiner echten Anlage ([Einzelheiten](../fronius-gen24/README.md#was-die-blueprints-tun)).

**Vollladen**

- Stufen **Aus / Erinnern / Aktiv**. Die Zeile darunter: „zuletzt voll vor 5 Tagen (24.11.) · fällig ab 08.12.“.
  Gleich nach dem Anlegen steht dort „noch nicht bekannt – zählt ab jetzt“; spätestens 10 Minuten später trägt der
  Wächter die aktuelle Zeit ein und zählt ab dann. Ein Neustart ist dafür nicht nötig.
- Ist der Akku länger als eingestellt nicht voll gewesen (Standard 14 Tage), kommt bei „Erinnern“ eine Meldung; bei
  „Aktiv“ lädt Home Assistant ihn nachts aus dem Netz auf 100 % – mit kleiner Leistung, nur noch 500 W (einstellbar), sobald
  die höchste Zelle eine hohe Spannung hat (oder über „Sanftes Netzladen“) – und stellt danach Ziel, Leistung und Dauer
  der Akku-Steuerung zurück.
- **Mit 2.0 und einem anderen Wechselrichter** (ab Akku-Steuerung 0.65.0 und 2.0.0b27): Kann 2.0 mit deinem Wechselrichter nicht
  selbst voll laden, kommt auch bei „Aktiv“ nur eine Meldung. Die Zeile beginnt dann mit „erinnert nur, lädt nicht“. Das sehen
  nur Admins. Stand die Stufe auf „Aus“, spricht die Rückfrage vor „Aktiv“ noch vom Laden aus dem Netz.
- Warum: Der Ladestand des BMS ist nach einem Vollladen am genauesten. Einzelheiten in der Fronius-Anleitung.

**Reserve nachführen** – für den Winter mit wenig PV

- Stufen **Aus / Beobachten / Aktiv**, dazu **Startwert** (z. B. 40 %) und **Untergrenze** (z. B. 5 %).
- Bis zum Startwert wird normal entladen, darunter nicht mehr. Sinkt der Ladestand durch den Eigenverbrauch des BMS
  (bei einer HVS gemessen rund 3 Punkte am Tag, beim HVM vermutlich weniger), senkt HA die Notstromreserve Schritt für Schritt mit – immer knapp über den
  Ladestand. Sonst würde der Wechselrichter gut 2 Punkte unter der Reserve aus dem Netz nachladen.
- Die Karte zeigt z. B. „hält bei 34 % (Start 40 %) · seit Sa., 28.11. · noch ~10 Tage bis 5 %“. Lädt PV den Akku
  über den Startwert, steht wieder „bereit“.
- **Nach dem Einschalten oder Höherstellen des Startwerts** dauert es 10 bis 15 Minuten, bis die Reserve steigt. So lange entlädt der
  Akku noch. Liegt er dann schon unter dem Startwert, hält er beim aktuellen Ladestand.
- **Entlädt der Akku trotzdem weiter** (ab 1.62.0, Stufe „Aktiv“), kommt eine Meldung in der Seitenleiste, und die Karte zeigt
  24 Stunden lang „Reserve hat nicht gehalten“. Sie kommt, wenn der Ladestand unter der Reserve viel schneller sinkt als durch den
  Eigenverbrauch, meist nach einer halben bis einer Stunde. Gesenkt wird die Reserve trotzdem weiter. Was zu prüfen ist, steht unter
  [Wenn etwas nicht klappt](#wenn-etwas-nicht-klappt).
- Pause bei Laden & Halten, Entlade-Bremse, Kalibrierhilfe und „Laden aus Netz“. Solange die Reserve hält, wird der Akku nie leer – das
  BMS kalibriert unten nicht. Welche Einstellung das Nachladen auslöst, ist nicht bei jeder Anlage gleich: zuerst
  „Beobachten“ und ein Test (Fronius-Anleitung).
- **Andere Wechselrichter:** an einem Fronius GEN24 entwickelt, an anderen nie getestet. **Bei Sungrow, SMA und GoodWe nicht
  auf „Aktiv“ stellen:** Ein Sungrow lädt aus dem Netz nach, sobald der Ladestand unter der Reserve liegt, und SMA und GoodWe
  sehen die Reserve nicht zum laufenden Schreiben vor (Flash-Speicher). Mehr steht in der Beschreibung des Blueprints.
- **Notstrom:** Am Fronius GEN24 vermutlich nur mit eingerichtetem Notstrom (PV Point oder Full Backup). An einer Anlage
  ohne Notstrom hielt der Wechselrichter die Notstromreserve nicht, der Akku entlud darunter. Beobachtet an einer Anlage,
  nicht belegt. Dasselbe gilt dann für die Entlade-Bremse.
- **Nimmt der Wechselrichter den Wert nicht an** (ab 1.62.6), versucht es die Automation 30 Minuten lang alle 5 Minuten,
  danach einmal je Stunde, und die Karte zeigt „Wechselrichter nimmt die Reserve seit … nicht an“. Eine geänderte
  Einstellung oder ein Neustart versucht es sofort. Ganz aufhören würde sie nicht: Bliebe die Reserve stehen, könnte der
  Wechselrichter aus dem Netz nachladen. Vorher schrieb sie dann immer alle 5 Minuten. Für Wechselrichter, die die
  Reserve im Flash speichern, bleibt es bei der Warnung oben.

**Lade-Bremse**

- Stufen **Aus / Beobachten / Aktiv**. Erreicht die höchste Zelle beim Laden den Startwert (Standard 3,45 V), senkt
  HA die PV-Ladeleistung in 20-%-Schritten (nie unter „Mindestens“) und gibt sie unter „Freigabe unter“ wieder frei.
  Kommt die Zelle nicht so weit herunter, gibt sie erst frei, wenn der Akku 10 Minuten nicht geladen hat (ab 1.74.0; vorher
  genügten eine Wolke oder 99,5 % Ladestand).
- In „Beobachten“ steht nur im Logbuch, was sie tun würde. „Letzte Eingriffe“ unten zeigt die Einträge.

**Lade-Grenze** (ab 1.53.0)

- Stufen **Aus / Beobachten / Aktiv**. Der Akku lädt aus PV höchstens mit „Höchstens“ (Standard 5 kW) – ab „Ab
  Ladestand“ (Standard 80 %) oder mit „Immer begrenzen“ bei jedem Ladestand. Was er darüber nicht nimmt, geht ins Netz.
- HA stellt den Wechselrichter dafür auf „PV-Ladebegrenzung“, sobald der Akku nahe an der Grenze lädt, und zurück auf
  „auto“, wenn er 2 Minuten nicht mehr lädt. Die Lade-Bremse hat Vorrang und gibt danach an die Grenze zurück.
- Begrenzt sie gerade, steht im Status „begrenzt gerade auf 5 kW“ und oben „Das Laden ist begrenzt“. Beim Laden aus dem
  Netz gilt die Netz-Ladeleistung, nicht die Grenze. Einzelheiten in der Fronius-Anleitung.
- **Grenze je Turm** (ab 1.63.0, nur mit mehreren Türmen sichtbar): An, gilt „Höchstens“ je Turm – die Automation nimmt
  es mal der Anzahl Türme (Sensor „Towers“ von byd_hvs, ohne gültigen Wert ein Turm). Darunter steht, was ein Turm
  allein höchstens bekommt, z. B. „Ein Turm allein bekommt am Ladeende bis zu 6,0 kW (≈ 0,94 C)“: Am Ladeende geht oft
  ein Turm vor dem anderen vom Link, dann bekommt der andere die ganze Leistung. Braucht den Blueprint ab 1.63.0. Der
  Schalter erscheint erst, wenn der Sensor „Towers“ mehr als einen Turm meldet – ist er deaktiviert, unter Einstellungen →
  Geräte & Dienste → BYD aktivieren.

**Sanftes Netzladen**

- Die Lade-Bremse wirkt nur in „Automatik“. Beim Laden aus dem Netz senkt stattdessen Sanftes Netzladen die
  Netz-Ladeleistung in zwei Stufen, sobald die höchste Zelle gegen Ende steigt (Standard ab 3,40 V auf 1,2 kW, ab
  3,41 V auf 0,6 kW). Die erreichte Stufe gilt bis zum Ende der Ladung; die Leistung der Akku-Steuerung bleibt für die
  nächste Ladung, wie sie war.
- Die Karte zeigt während der Ladung z. B. „senkt das Laden aus dem Netz auf 600 W (Stufe 2)“. In „Beobachten“ steht
  nur im Logbuch, auf wie viel es senken würde.
- Ob es den Zellen hilft, ist noch nicht belegt; die Ladung dauert etwas länger. Einzelheiten in der Fronius-Anleitung.
- **Leistung je Turm** (ab 1.63.0, Feineinstellungen, nur mit mehreren Türmen sichtbar): An, gelten die Leistungen der
  Stufen je Turm (mal Anzahl Türme, wie bei der Lade-Grenze); der Hinweis darunter nennt, was ein Turm allein am
  Ladeende bekommt. Braucht den Blueprint ab 1.63.0.

**Kalibrierhilfe**

- Begrenzt nachts bei niedrigem Ladestand das Entladen auf wenige hundert Watt, damit das BMS seine
  SOC-Feinkalibrierung machen kann. Sie begünstigt die Kalibrierung, erzwingen lässt sie sich nicht.
- Während Laden & Halten pausiert sie.
- Nimmt der Wechselrichter die Entladeleistung 10 Minuten lang nicht an, meldet sie das einmal (ab Paket 1.79.5). Der Durchgang zählt dann nicht.
- „laut BMS zuletzt kalibriert …“ erscheint, wenn das BMS-Log (Schritt 8) eingerichtet ist.

**Entlade-Bremse**

- Für einen Akku mit schwacher Zelle: Fällt die tiefste Zelle am Entladeende unter die Schwelle (Standard 3,00 V),
  hebt HA die Notstromreserve auf den aktuellen Ladestand an. Der Akku entlädt sich nicht weiter, das Haus nimmt den
  Rest aus dem Netz – sonst zöge die Last die schwache Zelle bis ≈ 2,85 V herunter.
- Freigabe, sobald der Ladestand wieder 3 Punkte über der gesetzten Reserve liegt, bei Stromausfall sofort. Während Laden & Halten schreibt sie die Reserve nie.
- Stellst du die Notstromreserve um, während sie hält, gilt dein Wert ab dann als Ausgangswert. Ist die Zelle wieder zu tief, bremst sie nach 1 bis
  11 Minuten neu (ab Paket 1.79.6, vorher erst nach dem nächsten Laden). Willst du weiter entladen, stelle die Stufe auf „Aus“ oder „Beobachten“.
- Alle 14 Tage darf der Akku einmal bis leer laufen, damit das BMS unten kalibriert (braucht den Sensor „SOC-Sprung
  unten“ der Begleit-Integration ab 0.3.0).
- Die Karte zeigt „hält den Akku: Notstromreserve … (vorher …)“, solange sie eingreift. Zuerst „Beobachten“.

---

# Teil 3

## Nach jedem Update

Ab Paket 1.35.2 und Begleit-Integration 0.10.2 beginnt jeder Release-Text mit **einer Zeile**. Sie sagt, was nach dem
Update zu tun ist:

| erste Zeile | was zu tun ist |
|---|---|
| **Nach dem Update: nichts tun** | Seite neu laden. Zeigt Akku-Zellen ganz unten in „Akku-Info“ danach noch die alte Version: Strg+F5 (Mac: Cmd+Shift+R, Safari: Option+Cmd+R), sonst den Browser-Cache leeren; App: Einstellungen → Companion App → Fehlerbehebung → *Frontend-Cache zurücksetzen*. Fertig. |
| **Nach dem Update: Blueprints aktualisieren drücken** | Als Admin in der Akku-Steuerung „Blueprints älter als das Paket“ → **Ansehen** → **Aktualisieren** ([so geht es](#blueprints-aktualisieren-in-der-karte)). |
| **Nach dem Update: Helfer anlegen drücken** | Als Admin in der Akku-Steuerung „Helfer des Pakets fehlen“ → **Ansehen** → **Anlegen** ([so geht es](#helfer-anlegen-in-der-karte)). Wer die Helfer aus der YAML-Datei hat: die Datei neu kopieren und neu starten. |
| **Nach dem Update: HA neu starten** | Einstellungen → System → ⏻ oben rechts → **Home Assistant neu starten**. Meist bei der Begleit-Integration. |

Braucht ein Update mehr als eins, stehen alle Schritte in dieser Zeile. Die Release-Texte stehen auf GitHub unter
**Releases** ([Karten](https://github.com/jdeixi/ha-byd-hvs-hvm-logger/releases),
[Begleit-Integration](https://github.com/jdeixi/ha-byd-hvs-hvm-logger-integration/releases)). Was man von Hand kopiert
hat (Skripte, YAML-Dateien), erneuert kein Update – siehe die Tabelle im nächsten Abschnitt.

## Updates: Karten kommen von selbst, Blueprints und Helfer nicht

Der Marketplace (früher HACS) aktualisiert nur, was er selbst installiert hat. Alles, was man von Hand eingebaut hat,
bleibt auf dem alten Stand, bis man es selbst erneuert.

| Teil | kommt mit dem Update? | so wird er aktuell |
|---|---|---|
| **Karten** (dieses Paket) | ja | Update im Marketplace installieren, dann die Seite neu laden – der Marketplace ändert die Adresse der Ressource, das genügt meist. Von Hand eingetragen: die Zahl nach `?v=` in der Ressource erhöhen. Zeigt sich noch die alte Fassung: siehe Fehlerbehebung „Neue Funktion fehlt nach Update“. Deine Karten-Einstellungen bleiben. |
| **Begleit-Integration** | ja, als eigenes Update | Update im Marketplace installieren, dann Home Assistant neu starten. |
| **Blueprints** | **nein** – die Karte bietet es an | Mit der Karte **Akku-Steuerung** (ab 0.27.0): Ist ein Blueprint in Home Assistant älter als im Paket, zeigt sie Admins „Blueprints älter als das Paket“ → **Ansehen** → **Aktualisieren** – siehe [Blueprints aktualisieren in der Karte](#blueprints-aktualisieren-in-der-karte). Ohne die Karte wie bisher: über einen Link importiert: Einstellungen → Automationen & Szenen → Blueprints ([↗ öffnen](https://my.home-assistant.io/redirect/blueprints/)) → ⋮ beim Blueprint → **Blueprint erneut importieren**. Von Hand kopiert: die Datei neu kopieren (überschreiben), dann Entwicklerwerkzeuge → YAML → „Automationen“ neu laden. Die Automationen behalten ihre Eingaben. |
| **Helfer** (`helfer/byd_akku_zellen.yaml`, `fronius-gen24/akku_steuerung_helfer.yaml`) | **nein** – die Karte bietet es an | Helfer der Akku-Steuerung: Fehlt einer, zeigt die Karte **Akku-Steuerung** (ab 0.28.0) Admins „Helfer des Pakets fehlen“ → **Ansehen** → **Anlegen** – siehe [Helfer anlegen in der Karte](#helfer-anlegen-in-der-karte). Wer die Helfer aus der YAML-Datei hat, bleibt bei der Datei: neu nach `/config/packages/` kopieren → Konfiguration prüfen → Home Assistant neu starten. Bestehende Werte bleiben. |
| **Skripte** (Importer; Archiv und BMS-Log nur ohne Begleit-Integration) | **nein** | Datei neu kopieren. |

Ob eine Version neue Blueprints oder Helfer braucht, sagt die erste Zeile ihres Release-Textes – siehe
[Nach jedem Update](#nach-jedem-update).

**Importiert oder kopiert?** Ein über den Link importierter Blueprint liegt unter `blueprints/automation/jdeixi/` und
lässt sich erneut importieren. Ein von Hand kopierter liegt dort, wo man ihn hingelegt hat (in dieser Anleitung
`blueprints/automation/ha-byd-hvs-hvm-logger/`), und kennt keine Quelle – „Blueprint erneut importieren“ geht dann
nicht. Bei **einem** Weg bleiben: Wer kopiert hat und danach einen Import-Link benutzt, hat den Blueprint zweimal, und
die bestehenden Automationen hängen weiter am alten.

### Blueprints aktualisieren in der Karte

Ab Paket 1.33.0 trägt jeder Blueprint seinen **Stand**: die Paket-Version, in der er sich zuletzt geändert hat (im Kopf
der Datei, z. B. `author: ha-byd-hvs-hvm-logger 1.30.0`). Die Karte Akku-Steuerung (ab 0.27.0) kennt die Stände des
installierten Pakets und vergleicht sie mit den Blueprints in Home Assistant – nur für Admins, höchstens alle 10 Minuten.

1. Ist ein Blueprint älter, zeigt die Karte die Zeile **„Blueprints älter als das Paket: 3.“** – auf der Seite
   „Steuerung“ ganz oben, sonst über den Modus-Knöpfen. ✕ blendet sie aus, bis ein Paket wieder neuere Blueprints bringt.
2. **Ansehen** listet jeden betroffenen Blueprint: Datei, „Stand alt → neu“ und die Automation, die ihn nutzt. Ohne
   Haken bleibt ein Blueprint, wie er ist.
3. **Aktualisieren** überschreibt die gewählten Dateien mit der Fassung aus dem Paket – gleich, ob importiert oder von
   Hand kopiert, und in der Sprache, die dort liegt (`…_en.yaml` bleibt englisch).

<img src="bilder/de/36-blueprints-aktualisieren.png" width="420" alt="Fenster „Blueprints aktualisieren“ mit drei Blueprints">

Was man dazu wissen muss:

- **Die Dateien werden überschrieben, ein Zurück gibt es nicht.** Eigene Änderungen im Blueprint gehen verloren, auch
  die Kommentare (Home Assistant schreibt die Datei in seiner eigenen Schreibweise). Die Eingaben in den Automationen
  bleiben. Wer sichergehen will, macht vorher eine Sicherung.
- **Home Assistant startet sofort die Automationen neu, für die sich etwas ändert** – ohne Neustart. Läuft dort gerade
  ein Ablauf, bricht er ab. Darum fragt die Karte nach, wenn der Akku nicht auf „Automatik“ steht oder Laden & Halten,
  Vollladen, eine der Bremsen, die Kalibrierhilfe, Spitzen kappen, Einspeisen oder (ab 1.79.0) die Lade-Grenze gerade eingreift. Automationen, für die sich nichts ändert, laufen ungestört weiter.
- **„Stand unbekannt“:** Blueprints aus einem Paket vor 1.33.0 tragen noch keinen Stand. Nach dem Update auf 1.33.0
  stehen darum einmal alle in der Liste – auch die, die inhaltlich schon aktuell sind. Einmal aktualisieren, dann
  stimmt die Anzeige.
- Die Karte fasst nur Blueprints dieses Pakets an (Dateiname und `author`-Zeile müssen passen), egal in welchem Ordner.
  Blueprints, die es in Home Assistant noch nicht gibt, legt sie nicht an – die importiert man wie bisher.
- Die neuen Fassungen stehen in der Datei `ha-byd-hvs-hvm-logger-blueprints.js`, die mit den Karten installiert wird;
  die Karte lädt sie erst beim Aktualisieren, aus dem eigenen Home Assistant, nicht aus dem Internet. Wer die Karten
  von Hand kopiert: diese Datei mitkopieren.
- **Mit 2.0 (BYD HVS/HVM Manager, ab 1.74.0):** Die Liste nennt nur noch Blueprints, die eine **eingeschaltete** Automation
  benutzt. Was 2.0 schon übernommen hat, braucht keine neue Fassung.
- Abschalten: `blueprints: false` in der Karte. In `layout: now` gibt es die Zeile nicht.
- Skripte aktualisiert die Karte nicht – dafür gilt die Tabelle oben. Fehlende Helfer legt sie an, siehe nächster
  Abschnitt.

### Helfer anlegen in der Karte

Die Akku-Steuerung braucht Helfer (Modus, Leistung, Ziel, die Stufen der Funktionen …). Bisher kamen sie nur aus der
Datei `fronius-gen24/akku_steuerung_helfer.yaml` – kopieren, prüfen, neu starten, und bei jeder Version mit neuen
Helfern wieder. Ab Akku-Steuerung 0.28.0 (Paket 1.33.0) kann die Karte sie anlegen: dieselben 66 Helfer mit denselben
Entitäts-IDs, Grenzen und Vorgaben wie in der Datei (einen davon erst, wenn du „Spitzen kappen ohne Web-Zugang“ einschaltest) – so, als hätte man sie unter Einstellungen → Geräte & Dienste →
Helfer selbst angelegt. Nur für Admins.

1. Fehlt ein Helfer des Pakets, zeigt die Karte die Zeile **„Helfer des Pakets fehlen: 65.“** (so viele sind es bei
   einer frischen Installation) – auf der Seite „Steuerung“ ganz oben, sonst über den Modus-Knöpfen. ✕ blendet sie
   aus, bis ein weiterer Helfer fehlt.
2. **Ansehen** listet die fehlenden Helfer mit Name und Entitäts-ID. Ohne Haken wird ein Helfer nicht angelegt.
3. **Anlegen** legt die gewählten an, einen nach dem anderen. Das dauert wenige Sekunden, ein Neustart ist nicht nötig.
   Die Karte zeigt die neuen Funktionen, sobald das Fenster zu ist. Ab Paket 1.79.0 heißen neue Helfer in der Sprache der
   Karte (alle zwölf), davor nur deutsch oder englisch; schon angelegte behalten ihren Namen.
4. Ab Paket 1.39.0 kommen die neuen Helfer in die **Kategorie „BYD Akku“** – unter Einstellungen → Geräte & Dienste →
   Helfer stehen sie dann beisammen. Stehen schon Helfer des Pakets in einer Kategorie (auch umbenannt), kommen die
   neuen dorthin; eine Kategorie „BYD Akku“, die es schon gibt, wird genommen, sonst angelegt. Klappt das nicht, sind
   die Helfer trotzdem da, nur ohne Kategorie (das Fenster nennt die Kategorie dann nicht).

<img src="bilder/de/37-helfer-anlegen.png" width="420" alt="Fenster „Helfer anlegen“ mit der Liste der fehlenden Helfer">

Was man dazu wissen muss:

- **Jeder neue Helfer beginnt mit der Vorgabe des Pakets:** alle Stufen auf „Aus“, der Modus auf „Automatik“, Schalter
  aus, Zahlen auf dem Wert aus der Datei. Eingeschaltet wird dadurch nichts. Ausnahme ab Paket 1.43.3: Der
  **Ziel-Ladestand** beginnt bei 100 % statt beim kleinsten Wert 10 % – sonst endete „Laden aus Netz“ gleich wieder, weil
  das Ziel schon erreicht wäre. Kennt Home Assistant noch einen alten Wert über 10 %, bleibt der. Für „Entladen“ das
  Ziel vor dem Start unter den Ladestand stellen.
- **Was die Karte anbietet:** alle Helfer des Pakets, die es in Home Assistant nicht gibt – auch die für Funktionen, die
  man (noch) nicht nutzt; ohne Haken bleiben sie weg. Nicht angeboten wird ein Helfer, dessen Aufgabe in der Karte ein
  eigener Helfer übernimmt (z. B. `power_entity: input_number.meine_leistung`).
- **Gibt es die Automationen schon,** bemerken sie die neuen Helfer sofort. Die Automation der Akku-Steuerung stellt
  dabei den Wechselrichter einmal auf „Automatik“, wenn der Modus-Helfer neu entsteht – das Fenster sagt es dazu.
  Steht der Akku nicht auf „Automatik“ oder greift gerade etwas ein (Laden & Halten, Vollladen, eine Bremse …), fragt
  die Karte erst nach.
- **Umstieg von der YAML-Datei** (Datei aus `/config/packages/` entfernt, Home Assistant neu gestartet, dann in der
  Karte angelegt): Zahlen, Texte und Zeiten bekommen ihren letzten Wert zurück, solange Home Assistant ihn noch kennt
  (einige Tage; das Fenster nennt „Schon einmal da gewesen“). Stufen, Modus und Schalter beginnen bei „Aus“ bzw.
  „Automatik“ – die Stufen danach wieder einstellen. Vier Zahlen mit eigener Vorgabe in der Datei (Vollladen alle …
  Tage; Start, Freigabe und Mindestleistung der Lade-Bremse) stehen wieder auf dieser Vorgabe. **Danach Home Assistant
  einmal neu starten** – das Fenster sagt es: Automationen, die zu einer Uhrzeit aus einem dieser Helfer auslösen
  (Ende des Netzladens, „Halten bis“), tun das sonst nicht. Nötig ist der Umstieg nicht, die Datei funktioniert weiter.
- **Nicht mischen:** Wer die Helfer aus der YAML-Datei hat, kopiert bei neuen Helfern weiter die Datei (das Fenster
  weist darauf hin). Legt man die fehlenden stattdessen in der Karte an und kopiert die Datei später neu, gewinnt die
  Datei, die Werte bleiben – aber Home Assistant schreibt bei jedem Start je doppeltem Helfer eine Fehlerzeile ins
  Protokoll („does not generate unique IDs“). Aufräumen: die doppelten unter Einstellungen → Geräte & Dienste → Helfer
  löschen und Home Assistant gleich neu starten (bis dahin fehlt der Helfer).
- **Deaktivierte Helfer** legt die Karte nicht an (Home Assistant vergäbe eine ID mit „_2“). Sie stehen in der Liste
  mit dem Hinweis, den Helfer wieder zu aktivieren.
- Die Karte legt nur Helfer an – keine Sensoren, keine Automationen. Sie ändert und löscht keinen bestehenden Helfer.
  Löschen kann man die angelegten jederzeit unter Einstellungen → Geräte & Dienste → Helfer.
- Abschalten: `helpers: false` in der Karte. In `layout: now` gibt es die Zeile nicht.

### Einrichtung in der Karte

Die Karte stellt nur Helfer ein; am Wechselrichter schaltet erst eine Automation aus dem Blueprint des Pakets. Ab
Akku-Steuerung 0.30.0 (Paket 1.33.0) legt die Karte die Automationen der beiden Grundfunktionen selbst an:
**Akku-Steuerung** (Laden aus dem Netz – die Grundlage für alles) und **Laden & Halten**. Ab Akku-Steuerung 0.41.0
(Paket 1.53.0) auch die der **Lade-Grenze** (höchste Ladeleistung aus PV). Nur für Admins. Mit der Integration
„BYD HVS/HVM Manager“ (2.0) gibt es die Einrichtung ab Akku-Steuerung 0.41.1 (Paket 1.53.1) nicht – dort steuert
2.0 die Funktionen selbst.

1. Fehlt eine dieser Automationen, zeigt die Karte die Zeile **„Einrichtung: Die Automation fehlt für …“** – dort,
   wo auch „Helfer des Pakets fehlen“ steht. Sie erscheint erst, wenn die Helfer da sind und fronius_modbus
   eingerichtet ist (die Karte sucht eine Auswahl mit den Optionen `auto` und `charge_from_grid`). Die Lade-Grenze
   nennt die Zeile erst, wenn ihre Stufe nicht auf „Aus“ steht – im Fenster steht sie immer, auf „Aus“ aber nicht
   vorausgewählt (ein Haken genügt).
2. **Ansehen** → Schritt 1 zeigt, was es schon gibt und was fehlt. Was es schon gibt, bietet die Karte nicht an – auch
   nicht, wenn die Automation ausgeschaltet, nicht verfügbar oder deaktiviert ist.
3. Schritt 2: die Entitäten des Wechselrichters – Speicher-Steuermodus, Netz-Ladeleistung, Netz-Entladeleistung, für
   Laden & Halten die Notstromreserve, für die Lade-Grenze die PV-Ladebegrenzung, für beide wahlweise ein
   Notstrom-Sensor. Die Karte schlägt vor, was sie an der
   Integration fronius_modbus erkennt. **Bitte prüfen** – unter einer Auswahl steht, welche Automationen die Entität
   schon benutzen.
4. Schritt 3: die Vorschau – welche Blueprint-Datei angelegt wird (falls sie fehlt: unter
   `blueprints/automation/jdeixi/`, wo sie auch der Import-Link ablegt), welche Automation, mit welchen Entitäten.
   Home Assistant löst den Blueprint dabei zur Probe auf. Bis hierher ist nichts geändert.
5. **Anlegen.** Die Automation der **Akku-Steuerung entsteht ausgeschaltet** – solange ändern die Modus-Knöpfe nur den
   Helfer. **Einschalten …** ist ein eigener Schritt mit Rückfrage: Sie zeigt, worauf der Speicher-Steuermodus gerade
   steht. Steht der Akku-Modus auf „Automatik“ und der Wechselrichter auf Laden aus dem Netz oder Entladen ins Netz,
   stellt die Automation ihn binnen 5 Minuten auf `auto` zurück. Die Automation für **Laden & Halten** ist sofort
   bereit, tut aber nichts, solange Laden & Halten aus ist. Die Automation der **Lade-Grenze** entsteht eingeschaltet:
   Auf „Aus“ tut sie nichts, auf „Beobachten“ schreibt sie nur ins Logbuch, in den Wechselrichter erst auf „Aktiv“.

<img src="bilder/de/39-einrichtung.png" width="420" alt="Fenster „Einrichtung“, Schritt 3: die Vorschau">

Was man dazu wissen muss:

- **Die Karte fasst nichts Vorhandenes an:** keine Automation, keinen Helfer, keine fremde Blueprint-Datei. Liegt am
  Ziel eine Datei, die nicht aus dem Paket stammt, legt sie nichts an.
- **Zwei Automationen für dieselbe Funktion** (ab Paket 1.44.0): Wer zusätzlich eine von Hand aus demselben Blueprint
  angelegt hat und beide eingeschaltet lässt, hat zwei Automationen, die dasselbe schalten. Die Karte zeigt dann die
  Zeile **„Akku-Steuerung: 2 Automationen sind gleichzeitig an (…)“** mit dem Knopf **Automationen** (zur Liste in Home
  Assistant) – eine davon ausschalten oder löschen. Gezählt werden nur Automationen am selben Helfer: Eine zweite
  Akku-Steuerung für einen zweiten Wechselrichter mit eigenem Modus-Helfer zählt nicht. ✕ blendet die Zeile aus, bis
  eine weitere dazukommt.
- **Wann sie nichts anlegt** (das Fenster nennt den Grund): Helfer fehlen (Knopf „Helfer anlegen …“), die
  Blueprint-Datei ist älter als das Paket (Knopf „Blueprints aktualisieren …“), der Akku-Modus steht nicht auf
  „Automatik“, Laden & Halten läuft, der Helfer „Reserve vorher“ ist noch gefüllt oder ein Eingriffs-Merker ist an;
  bei der Lade-Grenze: Sie steht auf „Aktiv“ oder ihr Merker sagt, dass sie gerade begrenzt. Solche Reste räumte eine
  neue Automation sofort auf und schriebe dabei in den Wechselrichter. Aus denselben Gründen entfernt die Karte nichts.
- **Karte und Automation benutzen dieselben Helfer:** Stehen in der Karte eigene Helfer (z. B.
  `power_entity: input_number.meine_leistung`), trägt die Karte sie in die Automation ein.
- **Sprache:** Läuft die Karte deutsch, nimmt sie die deutschen Blueprints, in jeder anderen Sprache die englischen (`…_en.yaml`).
- **Alles wieder entfernen …** (auf der letzten Seite) löscht nur die Automationen, die der Assistent angelegt hat –
  unter denselben Bedingungen wie beim Anlegen. Helfer und Blueprint-Dateien bleiben. Löschen kann man die
  Automationen auch unter Einstellungen → Automationen & Szenen (mit 2.0 ab 0.41.1 nur dort – das Fenster gibt es
  dann nicht).
- **Alle anderen Automationen** (Vollladen, Bremsen, Zeitplan …) legt man wie bisher aus ihren Blueprints an
  ([Schritt 9](#9-fronius-gen24-optional)). Die Tests an der Anlage ersetzt der Assistent nicht.
- Abschalten: `setup: false` in der Karte. In `layout: now` gibt es die Zeile nicht.

## HA Container oder Core (ohne Add-ons)

Das Paket läuft auch mit Home Assistant **Container** (Docker) und **Core**. Anders ist nur, wie Dateien nach
`/config` kommen und was ohne Add-ons fehlt.

- **Karten und Begleit-Integration:** wie in [Schritt 3](#3-karten-installieren) über den Marketplace (vor 2026.11:
  HACS). Dafür kopiert man keine Datei.
- **Helfer und die beiden Grund-Automationen** (Akku-Steuerung, Laden & Halten) legt die Karte an, siehe
  [Schritt 9](#9-fronius-gen24-optional). Die übrigen Blueprints holt man mit den Links **↗ importieren**. Kein
  Kopieren, kein Neustart.
- **Blueprints nie nach `/config/packages/` kopieren.** Dorthin gehören nur YAML-Pakete (Helfer, Sensoren, Teile mit
  Skript). Ein Blueprint dort gibt einen Konfigurationsfehler. Blueprints liegen unter `/config/blueprints/automation/`;
  dort legt sie der Import-Link oder die Karte ab.
- **Dateien nach `/config`** (nur für den Weg ohne Begleit-Integration oder die Helfer-Datei): `/config` im Container
  ist der Ordner am Rechner, den `docker-compose.yml` unter `volumes` einbindet (z. B. `./config:/config`). Dort
  hineinkopieren – mit dem Datei-Explorer, `scp` oder über die Freigabe des NAS. Bei Core ist es der
  Konfigurationsordner von Home Assistant. Danach Konfiguration prüfen und neu starten, wie im jeweiligen Schritt.
- **Ohne Add-ons** gibt es keinen File editor, kein Studio Code Server und kein Samba: Dateien am Rechner bearbeiten.
  Auch den Menüpunkt **Netzwerkspeicher** gibt es nicht. Für die Tageslogs die Freigabe am Rechner einhängen und dem
  Container als Volume geben ([Schritt 7](#7-ältere-daten-und-tagesarchiv-optional), Punkt Tageslogs).
- **Skripte** (Tagesarchiv und BMS-Log, nur ohne Begleit-Integration) laufen mit dem Python im Container, wie bei
  HA OS. Mit der Begleit-Integration braucht es sie nicht.
- **Alles andere** (Karten, Integration, Steuerung, Warnungen) geht wie bei HA OS.

## Alles wieder entfernen

Am besten in dieser Reihenfolge. Jeder Schritt geht auch für sich.

1. **Akku-Steuerung zuerst stilllegen** (nur mit dem Fronius-Teil): in der Karte den Modus auf **„Automatik“**,
   Laden & Halten aus, alle Stufen (Bremsen, Zeitplan, Lastspitzen …) auf „Aus“. Warten, bis der Speicher-Steuermodus
   des Wechselrichters auf `auto` steht und die Notstromreserve ihren gewohnten Wert hat (mit „Spitzen kappen ohne
   Web-Zugang“ mindestens vier Minuten). Sonst bleibt der
   Wechselrichter so, wie ihn die letzte Automation gelassen hat.
2. **Automationen löschen:** Einstellungen → Automationen & Szenen → jede Automation
   aus einem Blueprint des Pakets → ⋮ → **Löschen**. Die aus der Einrichtung löscht auch die Karte
   („Alles wieder entfernen …“ im Fenster [Einrichtung](#einrichtung-in-der-karte)).
3. **Blueprints löschen:** Einstellungen → Automationen & Szenen → Blueprints ([↗ öffnen](https://my.home-assistant.io/redirect/blueprints/)) → ⋮ →
   **Blueprint löschen**. Das geht erst, wenn keine Automation mehr daran hängt.
4. **Helfer:** In der Karte angelegte unter Einstellungen → Geräte & Dienste → Helfer
   ([↗ öffnen](https://my.home-assistant.io/redirect/helpers/)) löschen. Aus YAML-Dateien (`akku_steuerung_helfer.yaml`, `byd_akku_zellen.yaml`):
   die Datei aus `/config/packages/` löschen. Ebenso `byd_bmslog.yaml` und die Archiv-Datei, falls eingebaut, und
   deren Skripte unter `/config/scripts/`. Danach Home Assistant neu starten.
5. **Karten:** von den Dashboards nehmen und das Dashboard „BYD Akku“ löschen (Einstellungen → Dashboards). Dann im
   Marketplace „HA BYD HVS/HVM Logger – Karten“ → ⋮ → **Entfernen**. Die Ressource trägt der Marketplace selbst aus.
   Von Hand installiert: die Ressource löschen (Einstellungen → Dashboards → ⋮ → Ressourcen) und den Ordner
   `/config/www/ha-byd-hvs-hvm-logger/`.
6. **Begleit-Integration:** Einstellungen → Geräte & Dienste → „BYD HVS/HVM Logger“ → ⋮ → **Löschen**. Dann im
   Marketplace entfernen und Home Assistant neu starten.
7. **Was bleibt:**
   - die Daten der Integration in `/config/byd_hvs_logger/` (Tagesarchiv, BMS-Log) und, falls vom Skript,
     `/config/byd_bmslog.db`. Löschen, wenn man sie nicht mehr braucht. Tageslogs in einem eigenen Ordner bleiben dort.
   - die Langzeitstatistik in Home Assistant, auch die aus dem Daten-Import. Die der vier Kennzahl-Sensoren bietet
     Entwicklerwerkzeuge → Statistik zum Löschen an, sobald es die Sensoren nicht mehr gibt.
   - byd_hvs und fronius_modbus: eigene Integrationen, sie bleiben.

## Wenn etwas nicht klappt

Mit der Begleit-Integration ab 0.8.0 zeigt Home Assistant unter **Einstellungen → Reparaturen** von selbst, wenn
byd_hvs nicht eingerichtet ist, die Modul-Sensoren fehlen oder der Balancing-Sensor deaktiviert ist – jeweils mit
dem Weg zur Lösung. Für eine Frage im Forum oder auf GitHub: Einstellungen → Geräte & Dienste → BYD HVS/HVM Logger
→ ⋮ → **Diagnosedaten herunterladen**. Die Datei enthält keine Seriennummer, keine Adresse und keine Ordner.

| Problem | Lösung |
|---|---|
| Karte zeigt „Keine Zelldaten“ | Ab Paket 1.30.0 sagt die Karte, was fehlt: byd_hvs ist nicht eingerichtet; oder die Modul-Sensoren fehlen – dann die byd_hvs-Option **Zelldaten pro Modul aggregieren** einschalten (Schritt 2); oder die Sensoren sind da und liefern gerade nichts (Akku erreichbar? Nach einem Neustart ein paar Minuten warten). |
| Kacheln oben (Ladestand, Leistung, Spannung, Temperatur, Gesundheit) bleiben leer, die Zellen sind da | Ab Paket 1.56.0 findet Akku-Zellen die Sensoren von byd_hvs auch unter anderer Entitäts-ID (z. B. `sensor.byd_battery_…_byd_state_of_charge` oder mit `_2` am Ende – so legen manche Fassungen von byd_hvs bzw. Home Assistant sie an) und sagt Admins unter den Kacheln, was fehlt. *Ausgeschaltet*: Einstellungen → Geräte & Dienste → byd_hvs → Entitäten → einschalten. Heißen die Sensoren ganz anders, in der Karte angeben: `entities: { soc: sensor.…, power: sensor.… }` – Schlüssel `soc`, `power`, `voltage`, `temp_min`, `temp_max`, `soh`. Was die Karte nutzt, zeigt das Fenster **Paket** unter „Sensoren von byd_hvs“ ([Paket](#paket)). Die Modul-Sensoren sucht sie nicht unter anderen IDs: Heißen sie anders, `prefix:` oder `towers:` / `modules:` setzen. Ab Paket 1.57.0 suchen **Akku-Bilanz** (Ladestand, Gesundheit, BMU-Zähler, Typ, Module, Türme) und **Akku-Steuerung** (Ladestand, Gesundheit, Typ, Module, Türme) genauso; fehlt der Ladestand, steht es dort für Admins mit dem Grund. Ganz anders benannt: in Akku-Bilanz `soc:`, in Akku-Steuerung `soc_entity:`. Die Einrichtung in Akku-Steuerung legt neue Automationen mit dem gefundenen Sensor an; schon angelegte behalten ihre Eingabe „Ladestand“ – dort von Hand ändern (Einstellungen → Automationen & Szenen). |
| Entlade-Bremse, Ausgleichs-Halten, Wochenbericht oder Frühwarnung finden einen Sensor nicht, er heißt z. B. `sensor.keller_byd_hvs_hvm_logger_…` | Beim Hinzufügen der Begleit-Integration wurde ein Bereich gewählt (Schritt 3), dann stellt Home Assistant dessen Namen voran. Entweder in der Automation den Sensor mit dem neuen Namen auswählen. Oder den alten Namen zurückholen: Einstellungen → Geräte & Dienste → BYD HVS/HVM Logger → Entitäten → Sensor anklicken → ⚙ → Entitäts-ID, dort den vorangestellten Bereich löschen. Verlauf und Statistik bleiben erhalten. |
| „Ausgleich unbekannt“ | Sensor „Tower 1 Balancing Status“ aktivieren, je Turm einer (Schritt 2). Die Akku-Info nennt Admins den fehlenden Sensor und führt mit einem Link zu byd_hvs. |
| „Konfigurationsfehler: custom element doesn't exist“ | Zuerst die Seite neu laden bzw. den Frontend-Cache der App zurücksetzen. Hilft das nicht, die Ressource prüfen: Einstellungen → Dashboards → ⋮ → **Ressourcen** ([↗ öffnen](https://my.home-assistant.io/redirect/lovelace_resources/)). Dort muss `/local/community/ha-byd-hvs-hvm-logger/ha-byd-hvs-hvm-logger.js` (JavaScript-Modul) stehen; bei HACS beginnt die Adresse mit `/hacsfiles/` statt `/local/community/`. Fehlt der Eintrag: „Ressource hinzufügen“ und genau diese Adresse eintragen. Wer die Ressourcen in YAML führt, trägt sie dort selbst ein. |
| Blueprint steht doppelt in der Liste | Einmal von Hand kopiert, einmal über einen Link importiert (Ordner `jdeixi/`). Bei einem Weg bleiben und den anderen Blueprint löschen, sobald keine Automation mehr an ihm hängt – siehe [Updates](#updates-karten-kommen-von-selbst-blueprints-und-helfer-nicht). |
| Blueprint oder Helfer ist nach einem Update noch der alte | Der Marketplace aktualisiert nur die Karten. Blueprints: in der Akku-Steuerung „Blueprints älter als das Paket“ → Ansehen → Aktualisieren ([so geht es](#blueprints-aktualisieren-in-der-karte)). Helfer: Fehlende legt die Akku-Steuerung an ([so geht es](#helfer-anlegen-in-der-karte)); mit der YAML-Datei von Hand – siehe [Updates](#updates-karten-kommen-von-selbst-blueprints-und-helfer-nicht). |
| Akku-Steuerung zeigt „Einrichtung: Die Automation fehlt für …“ | Als Admin: **Ansehen** und den drei Schritten folgen ([Einrichtung in der Karte](#einrichtung-in-der-karte)). Steht im Fenster „fehlt – geht gerade nicht“, nennt es den Grund (Helfer fehlen, Blueprint älter als das Paket, Akku-Modus nicht auf „Automatik“ …). |
| Die Modus-Knöpfe ändern am Wechselrichter nichts | Die Automation der Akku-Steuerung fehlt oder ist ausgeschaltet. Von der Karte angelegt: in der Zeile „Einrichtung: Die Automation … ist noch ausgeschaltet“ **Ansehen** → **Einschalten …**. Sonst Einstellungen → Automationen & Szenen. |
| Meldung „Akku-Steuerung – Achtung: Der Speicher-Steuermodus stand gleich nach der Korrektur wieder auf …“ oder „korrigiert“ alle 5 Minuten | Meist schreibt ein zweites Programm über Modbus in den Wechselrichter, z. B. ein anderes Modbus-Tool, die Ladeleistungsbegrenzung des BYD-Loggers oder evcc. Den Speicher darf nur eines steuern: das andere abschalten. Hinweise gibt das Protokoll von fronius_modbus (Einstellungen → System → Protokolle). Den Hinweis gibt es ab Paket 1.47.0 (Blueprint aktualisieren). |
| Meldung „Das Entladen ist seit 6 Stunden gesperrt“ | Jemand oder etwas außerhalb des Pakets hat das Entladen gesperrt, oder die Sperre blieb nach einem Absturz stehen. Nicht gewollt: in der Karte „Zurücksetzen“, oder in fronius_modbus den Speicher-Steuermodus auf „auto“ stellen. Gewollt, etwa während das Auto lädt: nichts tun. Mit „Handbetrieb“ kommt die Meldung nicht. Ab Paket 1.79.5 (Blueprint aktualisieren). |
| Akku-Steuerung zeigt „… 2 Automationen sind gleichzeitig an …“ oder eine Funktion „Mehrere Automationen an – schalten doppelt“ | Zwei Automationen aus demselben Blueprint sind an (z. B. vom Assistenten und von Hand angelegt) und schalten dasselbe doppelt. Eine davon ausschalten oder löschen: Knopf **Automationen** bzw. Einstellungen → Automationen & Szenen. |
| Akku-Steuerung zeigt „Helfer des Pakets fehlen“ | Als Admin: **Ansehen** → **Anlegen** ([Helfer anlegen in der Karte](#helfer-anlegen-in-der-karte)). Wer die Helfer aus der YAML-Datei hat: die Datei aus dem Paket neu kopieren und neu starten. Nicht gewünscht: ✕ oder `helpers: false`. Steht im Fenster „gibt es schon, ist aber deaktiviert“: den Helfer unter Einstellungen → Geräte & Dienste → Entitäten wieder aktivieren. |
| „Die Blueprint-Datei des Pakets ließ sich nicht laden“ | Neben der Karte fehlt `ha-byd-hvs-hvm-logger-blueprints.js`. Über den Marketplace: das Paket neu herunterladen. Von Hand kopiert: alle Dateien aus `dist/` kopieren, auch diese. Dann noch einmal „Aktualisieren“. |
| Neue Funktion fehlt nach Update | Welche Version der Browser ausführt, steht in Akku-Zellen ganz unten in „Akku-Info“ („Akku-Zellen 0.36.0 · Paket 1.49.0“; fehlt die Zeile ganz, ist die Karte älter als 0.36.0). Ist sie alt: Seite neu laden, dann Strg+F5 (Mac: Cmd+Shift+R, Safari: Option+Cmd+R); hilft das nicht, den Browser-Cache leeren („Bilder und Dateien im Cache“) bzw. in der App den Frontend-Cache zurücksetzen. Von Hand eingetragene Ressource: die Zahl nach `?v=` erhöhen – unter gleicher Adresse behielt der Browser im Versuch die alte Fassung sogar über Strg+F5 hinaus. Ab Paket 1.49.0 zeigt Akku-Zellen selbst einen gelben Hinweis, wenn auf dem Server schon eine neuere Paket-Version liegt, und holt sie dabei – dann genügt ein normales Neuladen (nur, wenn das Paket über seine eine Ressource geladen wird). Ab Paket 1.55.0 zeigt der Knopf **„Paket“** in Akku-Zellen jede Karte mit Version im Browser und auf dem Server; steht dort „mehrfach geladen“, ist das Paket zweimal eingetragen – den überzähligen Eintrag in den Ressourcen löschen. |
| Werte kommen selten | Abfrageintervall zu groß (byd_hvs: Vorgabe 600 s) – mit „⏱ Abfrage“ (Begleit-Integration) 30–60 s wählen oder in den Optionen von byd_hvs. |
| „Rückstand“ bleibt bei „lernt 0/100“, zeigt „Abfrage zu selten“ oder „Auslesen zu lang“ | Die Akku-Werte kommen zu selten, dann lernt der Sensor nichts. Die Grenze ist 80 s, bis Begleit-Integration 1.4.1 waren es 25 s ([mehr dazu](#abfrage-für-rückstand-je-modul)). Begleit-Integration aktualisieren und „⏱ Abfrage“ in der Karte auf 20 bis 60 s stellen. Steht sie schon dort: Gelernt wird nur bei Stromsprüngen ab 2 A und 30–90 % Ladestand, das dauert Tage. |
| byd_hvs ist zeitweise „nicht verfügbar“ | Ein paar Mal am Tag für rund 20 bis 40 Sekunden ist ab byd_hvs 0.9.0 normal, nach jeder fehlgeschlagenen Abfrage bei 30 Sekunden Abfrageintervall. Mit der Vorgabe von 600 Sekunden dauert es gut 10 Minuten ([was die Automationen dann tun](../fronius-gen24/README.md#wenn-die-byd-sensoren-kurz-ausfallen)). Öfter: Die BMU nimmt nur eine Verbindung an, also Be Connect oder Logger am PC schließen. |
| byd_hvs erreicht den Akku gar nicht mehr (im Protokoll „Timeout polling BYD HVS …“, beim Einrichten „Timeout connecting to the BYD battery“), obwohl er auf Ping antwortet | Zuerst Be Connect und jeden Logger schließen, die Adresse prüfen und ein paar Minuten warten. Bleibt es dabei, kann ein Neustart des Akkus helfen: In einem gemeldeten Fall half erst das. Schalte ihn genau so aus und wieder ein, wie es die Anleitung deines Akkus beschreibt. Solange er aus ist, liefert er auch keinen Notstrom. |
| Trend ist leer | Die Kennzahl-Sensoren (Schritt 5) sammeln ab dem Einbau; ältere Daten mit dem Daten-Import (Schritt 7). Gibt es `sensor.akku_schwachste_zelle_abweichung` gar nicht: Begleit-Integration ab 0.9.0 einrichten oder Schritt 5. Ist er „nicht verfügbar“ und unter Einstellungen → Reparaturen steht „Kennzahl-Sensoren liefern nichts mehr“: den Sensor dort wie beschrieben löschen. Sind in byd_hvs die Sensoren „Modules“ oder „Towers“ deaktiviert: aktivieren (die Begleit-Integration ab 1.0.1 rechnet auch ohne sie und nennt sie unter „Reparaturen“). |
| Daten-Import: „Dieser Sensor hat noch keine Langzeitstatistik“ | Der Sensor muss eine volle Stunde laufen. Danach die Dateien neu einlesen. |
| Daten-Import: „Gegenprobe passt nicht“ | Stimmt der Sensor, die Spalte und die Zeitzone der Dateien? Zeigt der Sensor etwas anderes als die Datei (z. B. nur einen Teil der PV), nicht übernehmen. |
| Daten-Import wurde unterbrochen | Karte wieder öffnen, unter „Frühere Importe“ auf „Rückgängig machen“ tippen und neu starten. |
| „Tag abspielen“ nur 10 Tage | Tagesarchiv (Schritt 7) und Begleit-Integration (Schritt 3) einrichten. |
| Meldung „Akku-Tagesarchiv fehlgeschlagen“ | Text der Meldung lesen. „Keine Modul-Sensoren“: byd_hvs-Option **Zelldaten pro Modul aggregieren** einschalten (Schritt 2). „Der Recorder von Home Assistant läuft nicht“: In `configuration.yaml` ist `recorder:` abgeschaltet oder der Recorder startet nicht (Einstellungen → System → Protokolle). Mit Begleit-Integration ab 1.0.0 gehen SQLite, MariaDB/MySQL und PostgreSQL; „nur mit der Standard-Datenbank SQLite möglich“ (bis 0.11.0) oder „nur SQLite wird unterstützt“ (Skript des Paketteils): auf Begleit-Integration 1.0.0 aktualisieren und „Tagesarchiv schreiben durch“ = Integration. Danach „Tagesarchiv jetzt schreiben“ drücken (Begleit-Integration); bei Erfolg verschwindet die Meldung. |
| Min/Max-Farben fehlen | „⇕ Skala“ → *Min/Max je Zelle* → Heute oder 24 h. Die Wahl gilt je Gerät. |
| Knopf „BMS-Log“ fehlt | Er kommt mit der Begleit-Integration (Schritt 3). Nötig sind beide Schritte: installieren und unter Geräte & Dienste hinzufügen; danach die Seite neu laden. Erscheint sie unter „Integration hinzufügen“ nicht, Home Assistant einmal neu starten. Ab Integration 0.2.0 liest sie das Log selbst, das Paket `bmslog` (Schritt 8) braucht es dann nicht. Ab 1.29.0 sagt es die Akku-Info selbst: gelber Hinweis unten, nur für Admins. |
| Akku-Info: Hinweis „Akku-Steuerung … nicht eingeschaltet“ | Neue Ansicht: Die Helfer der Akku-Steuerung gibt es, die Akku-Karte hat aber kein `control:`. Entweder `control:` eintragen (siehe „Was erscheint wann“ unter [Alles in einer Ansicht](#alles-in-einer-ansicht-neu--klassisch)) oder mit `control: false` sagen, dass die Steuerung hier nicht gewünscht ist – dann verschwindet der Hinweis. |
| Neue Ansicht: keine Akku-Steuerung, kein Reiter „Steuerung“ | Die Zeile `type: custom:reiter-neo-card` allein zeigt sie nicht, auch nicht nach Updates. Fronius-Teil einrichten (Schritt 9), dann `control:` und den Reiter `akku-steuerung-neo-card` eintragen – siehe „Was erscheint wann“ unter [Alles in einer Ansicht](#alles-in-einer-ansicht-neu--klassisch). Steht `control:` schon drin und fehlen Helfer, zeigt die Akku-Steuerung ab 0.25.0 oben einen gelben Kasten mit den fehlenden Helfern. Neu über „Karte hinzufügen“ eingefügt, trägt „Reiter Neo“ ab 1.29.0 beides selbst ein, wenn die Helfer da sind. Ab 1.43.0 einfacher: Karte bearbeiten → unter „Reiter“ „Steuerung“ ankreuzen. |
| BMS-Log: „Keine Ereignisliste gefunden“ | Im Paket `bmslog` steht `--json-out /config/byd_hvs_logger/bmslog/ereignisse.json` beim Sensor – Datei aktuell kopiert? Danach eine Stunde warten oder den Sensor aktualisieren. |
| „Laden & Halten“: Meldung „Achtung: Die Notstromreserve wurde nicht auf … % gesetzt“ | Der Akku wird dann nicht oder (nach einem gesenkten Ziel) zu hoch gehalten, die Meldung sagt, welches von beiden. Bei einem Wert über 95 % nimmt der Wechselrichter ihn womöglich nicht an: Mit dem Blueprint ab Paket 1.30.0 kommt das nur vor, wenn die „Höchste Notstromreserve“ angehoben wurde – dann wieder auf 95 % stellen. Mit einem älteren Blueprint: neu importieren. Sonst den Web-Zugang von fronius_modbus prüfen (Benutzer/Passwort) und ob der Wechselrichter erreichbar ist. Die Automation versucht es alle 15 Minuten wieder. Steht in der Meldung „Danach das Ziel noch einmal ändern“ (ab 1.79.0, ohne Netzladen oder wenn nur wenige Punkte fehlen), tut sie das nicht: Ziel dann selbst noch einmal ändern. |
| „Laden & Halten“: Meldung „Der Ladestand ist nicht lesbar …“ (ab 1.79.0) | Es hat 3 Minuten auf den Ladestand gewartet. Beim Start wird dann nicht gehalten: noch einmal starten, sobald er wieder da ist. Stand vom Halten davor noch eine höhere Notstromreserve, stellt es sie gleich zurück (ab 1.79.1). Sonst sagt die Meldung, was gilt. Kommt sie öfter: den Ladestand-Sensor in der Automation prüfen, am besten den des Wechselrichters nehmen. |
| „Laden & Halten“: Meldung „Der Start wurde unterbrochen …“ (ab 1.79.0) | Home Assistant oder die Automationen wurden neu geladen, während der Start auf den Ladestand wartete. Ab 1.80.4 kommt sie auch, wenn eine eigene Aktion beim Start scheitert (siehe Protokoll). Der Akku wird nicht gehalten: noch einmal starten. |
| „Reserve nachführen“: Logbuch „Achtung: Der Merker war beschädigt …“ (ab 1.80.4) | Der Helfer `input_text.akku_reserve_merker` wurde wohl von Hand geändert. Die Automation hat ihn geleert und läuft weiter. Die Reserve von vorher kennt sie nicht mehr: nach dem Ausschalten von Hand einstellen. |
| Meldung „Akku-Tagesarchiv fehlgeschlagen“: „Ladestand fehlt …“ oder „Leistung fehlt im Tagesarchiv“ (ab Begleit-Integration 1.6.4) | Den genannten Sensor von byd_hvs gibt es nicht, er ist deaktiviert oder nicht eindeutig zu finden. In Home Assistant unter Geräte & Dienste beim Eintrag von byd_hvs ansehen und aktivieren. Die Zellwerte des Tages sind gesichert. Kommen die Werte in den nächsten 9 Tagen dazu, schreibt die Integration den Tag neu. Was vor dem Aktivieren nie aufgezeichnet wurde, fehlt weiter. |
| Meldung „Akku-Tagesarchiv fehlgeschlagen“: „index.json …“ nicht lesbar oder fehlt (ab Begleit-Integration 1.6.4) | Das Verzeichnis des Archivs ist beschädigt. Die Tage selbst sind noch da, und es wird nichts überschrieben. Die Datei `/config/byd_hvs_logger/archiv/index.json` aus einer Sicherung von Home Assistant zurückholen, dann „Tagesarchiv jetzt schreiben“ drücken. Kommt die Meldung nur einmal, war die Datei kurz nicht lesbar: nichts tun. |
| „Laden & Halten“: Knopf grau, „Notstromreserve nicht gefunden“ | fronius_modbus braucht den Web-Zugang (Benutzer/Passwort der Fronius-Oberfläche); nur dann gibt es die Zahl „Notstromreserve“. Unter 2.0 mit einem anderen Wechselrichter heißt es ab 1.69.0 „Mit SMA nicht möglich“ (ohne Admin-Recht und ohne fronius_modbus: „Notstromreserve nicht gefunden – Laden & Halten schaltet nicht“). |
| fronius_modbus: „Anmeldung für die ausgewählte Web-API-Rolle fehlgeschlagen“, obwohl das Passwort stimmt | Sehr wahrscheinlich ist die Firmware des GEN24 zu alt (gemeldet mit 1.37.6-1): Auf 1.40.7-1 oder neuer aktualisieren, das Passwort in der Weboberfläche des Wechselrichters neu setzen, Wechselrichter und Home Assistant neu starten, dann neu anmelden. Mehr dazu, auch zu 1.42.9-1 und zum Betrieb ohne Web-Zugang, in der [Fronius-Datei unter „Voraussetzungen“](../fronius-gen24/README.md#voraussetzungen). |
| Lade-Bremse greift nicht | Sie arbeitet nur im Akku-Modus „Automatik“ und nur auf Stufe „Aktiv“. Beim Laden aus dem Netz ist „Sanftes Netzladen“ zuständig. |
| Lade-Grenze greift nicht | Sie greift erst, wenn der Akku mit mindestens 80 % der Grenze lädt, nur im Akku-Modus „Automatik“, nur auf Stufe „Aktiv“ und ohne „Immer begrenzen“ erst ab dem eingestellten Ladestand. Greift die Lade-Bremse ein, wartet sie. |
| Zeitplan: „wartet – ist Laden & Halten vom letzten Mal fertig, …?“ | Gibt es die Automation aus `fronius_akku_zeitplan.yaml` und ist sie eingeschaltet? Ist dort die „Notstromreserve“ eingetragen und gerade lesbar (fronius_modbus mit Web-Zugang)? Hat Laden & Halten seine Notstromreserve oder (ab 1.79.0) seine Entladesperre noch nicht zurückgestellt, wartet der Zeitplan darauf: Wechselrichter und fronius_modbus prüfen. |
| Teil „Lastspitzen“ oder „Einspeisen“ fehlt | Er erscheint, sobald `input_select.akku_lastspitzen` bzw. `input_select.akku_einspeisen` existiert. Als Admin in der Karte „Helfer des Pakets fehlen“ → **Ansehen** → **Anlegen** ([so geht es](#helfer-anlegen-in-der-karte)). Wer die Helfer aus der YAML-Datei hat: die Datei neu kopieren und Home Assistant neu starten. |
| Lastspitzen: keine Balken | Gibt es die Automation aus `fronius_akku_lastspitzen.yaml` und ist sie eingeschaltet? Der erste Wert kommt nach der ersten vollen Viertelstunde. |
| Lastspitzen: „Spitzen kappen: Automation fehlt“ (bis 1.71.2: „Keine Automation – schaltet nichts“, obwohl es die Automation Lastspitzen gibt) | „Spitzen kappen“ braucht eine zweite Automation, aus `fronius_akku_netzziel.yaml` (Einstellungen → Automationen & Szenen → Blueprints). Ohne sie wird nur gezählt und das Netzladen begrenzt. Wer nicht kappen will, schaltet „Spitzen kappen“ in der Karte aus. |
| Teil „Eigenverbrauch“ fehlt | Er erscheint mit `compact: true` oder `self_consumption: true`, wenn fronius_modbus mit Web-Zugang die Auswahl „Eigenverbrauchs-Optimierung“ hat. |
| Reserve nachführen: „Reserve des Wechselrichters nicht gefunden“ | Wie bei Laden & Halten braucht fronius_modbus den Web-Zugang. Andere Wechselrichter: in der Karte `reserve_follow: { reserve: number.… }` angeben – bei Sungrow, SMA und GoodWe aber nicht auf „Aktiv“ stellen (siehe „Reserve nachführen“). |
| Reserve nachführen hält nicht beim Startwert | Startwert in der Karte prüfen (nach dem Anlegen 5 %). Stufe „Aktiv“? Nach dem Einschalten dauert es 10 bis 15 Minuten. Bis 1.62.0 hielt sie gar nicht, wenn der Akku in dieser Zeit unter den Startwert fiel oder der Startwert bei laufendem Betrieb über den Ladestand gestellt wurde; die Karte zeigte dann weiter „bereit“. Abhilfe: Paket ab 1.62.1 **und** „Blueprints aktualisieren“, oder die Stufe auf „Aus“ und wieder auf „Aktiv“ stellen, wenn der Ladestand schon unter dem Startwert liegt (hält dann nach 10 bis 15 Minuten). Pausiert bei Laden & Halten, Entlade-Bremse, Kalibrierhilfe und „Laden aus Netz“. Logbuch „Akku Reserve nachführen“ ansehen. |
| Reserve nachführen: „Reserve hat nicht gehalten“, oder die Reserve sinkt alle 15 Minuten mit | Der Akku entlädt trotz Reserve. Im Verlauf von Home Assistant den Ladestand des Wechselrichters (fronius_modbus „Ladezustand“) und die „Notstromreserve“ nebeneinander ansehen. **Läuft der Ladestand unter die Reserve,** hält der Wechselrichter sie nicht. Zuerst prüfen, ob am Wechselrichter Notstrom eingerichtet ist (PV Point oder Full Backup): An einer Anlage ohne Notstrom hielt ein GEN24 die Notstromreserve nicht (beobachtet an einer Anlage, nicht belegt). Dann prüfen, ob der Speicher-Steuermodus auf `auto` steht und ob eine andere Automation die Reserve oder den Steuermodus ändert. **Bleibt er auf oder über der Reserve,** steht in der Automation unter „Ladestand“ ein anderer Sensor, der tiefer liegt: dort den des Wechselrichters eintragen. Bis das geklärt ist, die Stufe auf „Aus“ stellen. Bis 1.61.6 gab es keine Warnung, die Karte zeigte weiter „hält bei …“. |
| Akku-Bilanz: „Kein Akku in den Energie-Einstellungen“ | Einstellungen → Dashboards → Energie. Öffnet sich dabei das Energie-Dashboard (neuere Home-Assistant-Versionen), oben rechts auf den Stift tippen (am Handy: ⋮ → „Dashboard bearbeiten“). Dann im Abschnitt „Heimspeicher“ (ältere Versionen: „Batteriespeicher zuhause“) auf **Batteriesystem hinzufügen** und die Zähler für Laden und Entladen eintragen. Die Karte rechnet ab dem ersten Monat, für den es dazu Statistik gibt. |
| Fahrplan: „Keine Prognose: Der Akku entlädt sich, aber die Energie-Einstellungen … zeigen dafür keine Entladung“ oder „Prognose geschätzt: An n der letzten 14 Tage fehlen …“ | Einstellungen → Dashboards → Energie (öffnet sich das Energie-Dashboard: Stift oben rechts, am Handy ⋮ → „Dashboard bearbeiten“), Abschnitt „Heimspeicher“: Steht dort ein Batteriesystem mit je einem Zähler für Entladen und Laden? Nicht vertauscht, nicht zweimal derselbe? Zeigt das Energie-Dashboard für gestern Werte für den Akku? Danach die Seite neu laden. Nach neuen Zählern dauert es gut eine Woche, bis genug Tage da sind. |
| Akku-Bilanz: „Keine Strompreise“ | In den Energie-Einstellungen beim Netz Preise für Bezug und Einspeisung eintragen, oder in der Karte `price_import` / `price_export` setzen. |
| Akku-Bilanz: zu viele oder keine Zwangsnachladungen | `reserve` auf den Mindest-Ladestand des Wechselrichters setzen (Standard 5 %). Gezählt wird aus Stundenwerten – zwei Nachladungen in einer Stunde können als eine erscheinen. |
| Sanftes Netzladen greift nicht | Nur bei „Laden aus Netz“ (Steuermodus `charge_from_grid`) und Stufe „Aktiv“; es senkt nur und schreibt nie mehr als die Leistung der Akku-Steuerung. Im Logbuch (neuer: „Aktivität“) bei „Akku Sanftes Netzladen“ nachsehen. |

Fragen, Fehler, Ideen: [Issues auf GitHub](https://github.com/jdeixi/ha-byd-hvs-hvm-logger/issues).
