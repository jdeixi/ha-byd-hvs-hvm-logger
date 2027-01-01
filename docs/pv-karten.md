# PV-Karten: Statistik, Heatmap, Sonnen-Vorschau

Drei Karten für die PV-Anlage, dazu eine neue Ansicht, die sie mit dem Akku in einer Karte zeigt. Sie laden mit derselben Ressource wie die Akku-Karten (`ha-byd-hvs-hvm-logger.js`)
und brauchen keinen BYD-Akku – nur das **Energie-Dashboard** von Home Assistant (Solar, Netz, optional Akku).
Währung und Zeitzone kommen aus den HA-Einstellungen; Monatsnamen „Jänner/Jän“ erscheinen nur bei Land Österreich.

Ist das Energie-Dashboard noch leer, sagen die Karten das ab 1.79.4 und führen Administratoren mit einem Klick zu den Energie-Einstellungen.
Vorher stand dort nur, dass sich nichts laden ließ.

## Alles in einer Ansicht: Neu | Klassisch

Statistik, Heatmap, Sonnen-Vorschau und Akku in **einer** Karte mit Reitern – in einer neuen, ruhigeren Oberfläche mit
großen Zahlen. Rechts oben schaltet man zwischen **Neu** und **Klassisch** um (am Handy mit ⇆): „Klassisch“ zeigt dieselben Daten in den
bisherigen Karten. Die Wahl merkt sich jedes Gerät für sich, das Handy kann also anders stehen als der PC.
Ab 1.74.0 steht dort auch **[Neo 3](anleitung.md#neo-3)**, eine dritte Ansicht für Akku und Steuerung.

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

**Ohne YAML (ab 1.31.0):** Dieselbe Ansicht gibt es als eigenes Dashboard **„BYD Akku“** zum Auswählen (Einstellungen →
Dashboards → Dashboard hinzufügen). Es richtet sich bei jedem Öffnen selbst ein; die Einstellungen unten gibt man dort
unter `card:` an, die der Akku-Karte allein unter `akku:` (ab 1.31.1; sie kommen zu den gefundenen dazu) – siehe
[Anleitung](anleitung.md#alles-in-einer-ansicht-neu--klassisch).

**Was erscheint wann:** Mit der einen Zeile zeigt die Karte, was ohne weitere Einrichtung da ist. Der Rest kommt erst mit
den passenden Teilen. Updates ändern daran nichts: Sie tauschen nur die Karten aus, deine Einstellungen bleiben.

| Teil | erscheint |
|---|---|
| Statistik, Heatmap, Sonnen-Vorschau | sofort, mit dem Energie-Dashboard |
| Reiter „Akku“ mit Modulen, Akku-Info, Bilanz, „Tag abspielen“ (so weit der HA-Verlauf reicht, meist 10 Tage) | sofort, mit byd_hvs |
| Knopf „BMS-Log“, der volle „Verlauf“ (Module, Zellen, Ausgleich, Kapazität), ältere Tage abspielen | mit der Begleit-Integration ([Anleitung, Schritt 3](anleitung.md#3-karten-installieren)): installieren, unter Geräte & Dienste hinzufügen, Seite neu laden (erscheint sie dort nicht: Home Assistant einmal neu starten). Der „Verlauf“ füllt sich ab der ersten Nacht. Seinen Knopf gibt es auch ohne sie, dann zeigt er nur „Zyklen“. |
| Akku-Steuerung unter den Zellen | nur mit Fronius GEN24 Plus: erst den [Fronius-Teil](../fronius-gen24/README.md#einbau) einrichten, dann im Reiter „Akku“ `control:` eintragen (Beispiel unten) |
| Reiter „Steuerung“ | zusätzlich eine Zeile `custom:akku-steuerung-neo-card` in `tabs` (Beispiel unten) |

**Über „Karte hinzufügen“** (ab 1.29.0): Gibt es die Helfer der Akku-Steuerung schon (`input_select.akku_modus`),
trägt „Reiter Neo“ `control:` und den Reiter „Steuerung“ gleich mit ein, „Akku Neo“ `control:`. Ohne Helfer bleibt es
bei der einen Zeile; ab 1.36.0 kommt der Reiter „Steuerung“ trotzdem dazu, wenn es den Speicher-Steuermodus des
Wechselrichters gibt, und nennt die fehlenden Helfer (Admins legen sie dort an). Name und Beschreibung in der
Kartenauswahl stehen ab 1.36.0 in der Sprache des Dashboards (auf Englisch etwa „Tabs Neo“ und „Battery Neo“). Ab 1.30.0 kommt auch der **Trend** gleich mit, wenn es den Kennzahl-Sensor
`sensor.akku_schwachste_zelle_abweichung` gibt. Fehlt die Begleit-Integration, zeigt die Akku-Info Admins unten einen
gelben Hinweis mit Link auf die Anleitung. Ebenso, wenn es die Helfer der Akku-Steuerung gibt, die Akku-Karte aber kein
`control:` hat; mit `control: false` sagt man der Karte, dass die Steuerung hier nicht gewünscht ist, dann bleibt der
Hinweis weg.

**Über „Karte bearbeiten“** (ab 1.43.0, Home Assistant ab 2024.11): Das Formular zeigt die Reiter zum Ankreuzen, den
Reiter beim ersten Öffnen, den Trend-Sensor des Reiters „Akku“ und die Sprache. „Steuerung“ ankreuzen trägt den Reiter so
ein wie „Karte hinzufügen“. `control:` im Reiter „Akku“ selbst bleibt YAML (im Fenster **Code-Editor anzeigen**).

**Mit eigenen Einstellungen:** Jeder Reiter trägt eine Karte; sie nimmt dieselben Schlüssel wie die bisherige Karte
(nur `type` heißt anders). Reiter ohne `name` heißen nach ihrer Karte, in der Sprache von Home Assistant.

```yaml
type: custom:reiter-neo-card
tabs:
  - card:
      type: custom:pv-statistik-neo-card
      soc_entity: sensor.byd_state_of_charge
  - card:
      type: custom:mppt-heatmap-neo-card
      kwp: [6.0, 4.0]                  # Reihenfolge wie im Energie-Dashboard
  - card:
      type: custom:sonnen-vorschau-neo-card
  - card:
      type: custom:akku-neo-card
      watch: [15]
      trend: { entity: sensor.akku_schwachste_zelle_abweichung, days: 90 }
      control:                         # optional, nur mit der Akku-Steuerung (Fronius GEN24)
        mode_entity: input_select.akku_modus
        power_entity: input_number.akku_ladeleistung
        target_entity: input_number.akku_ziel_ladestand
        duration_entity: input_number.akku_hochstdauer
        end_entity: input_datetime.akku_steuerung_ende
        soc_entity: sensor.byd_state_of_charge
        brake: true
        modes: [Automatik, Laden aus Netz]
  - card:                              # optional: eigene Seite „Steuerung“ neben dem Akku (ab 1.22.0)
      type: custom:akku-steuerung-neo-card
```

| neue Karte | dieselben Einstellungen wie | zusätzlich |
|---|---|---|
| `akku-neo-card` | `akku-zellen-card` | `control`: Einstellungen der `akku-steuerung-card`, dann steht die Steuerung unter den Zellen. Ab 1.25.0: `soc_decimals` (Nachkommastellen des Ladestands, 0–2; ohne Angabe ab 1.72.0 eine, wenn es Zehntel gibt, sonst keine; gilt auch für die klassische Ansicht und die Akku-Steuerung) und `soc_entity` (eigener Sensor für den großen Ladestand und seine 24-h-Kurve, z. B. der des Wechselrichters in 0,1-%-Schritten; Module, Schätzungen und „Tag abspielen“ bleiben bei `entities.soc`) |
| `akku-steuerung-neo-card` | `akku-steuerung-card` | übernimmt `control` vom Reiter „Akku“; dieser zeigt dann nur noch, was gerade passiert, und bekommt den Knopf „Steuerung“ |
| `pv-statistik-neo-card` | `pv-statistik-card` | `vorschau`: Einstellungen der Sonnen-Vorschau für die Linie „erwartet“ (ohne Angabe: die des Reiters Sonnen-Vorschau) |
| `mppt-heatmap-neo-card` | `mppt-heatmap-card` | – |
| `sonnen-vorschau-neo-card` | `sonnen-vorschau-card` | – |
| `reiter-neo-card` | – | `tabs`, `key` (Name, unter dem die Auswahl gemerkt wird), `default` (Reiter beim ersten Öffnen: `statistik`, `heatmap`, `vorschau`, `akku`, `steuerung`), `language` |

- **Nur eine Karte mit Umschalter:** bei `tabs` nur einen Reiter angeben – dann fällt die Reiterleiste weg.
- **Nur die neue Fassung, ohne Umschalter:** die neue Karte direkt ins Dashboard setzen, z. B. `type: custom:akku-neo-card`.
- **Direkt-Link:** `…/meine-ansicht#akku` öffnet den Reiter „Akku“.
- **Reiter „Steuerung“** (ab 1.22.0): Alle Funktionen der Akku-Steuerung auf einer eigenen Seite, nach Laden, Reserve,
  Zellschutz und Netz geordnet; daneben (am Handy auf einer eigenen Seite) die Einstellungen der gewählten Funktion,
  was sie braucht, wofür sie Platz macht und was sie bremst. Oben steht, was der Akku gerade tut und welche Funktion
  steuert. Voraussetzung: Der Reiter „Akku“ hat `control`. Ohne diesen Reiter bleibt alles wie bisher.
- Zusätzliche Reiter dürfen jede andere Karte enthalten (`name` und `card` angeben).

### Neo 3 einstellen

Neo 3 (ab 1.74.0) braucht keine Einstellungen. Was der Knopf „Ansicht“ ändert, gilt nur auf einem Gerät. Eine Vorgabe für alle Geräte
steht bei der Akku-Karte (`akku-neo-card`, im Dashboard „BYD Akku“ unter `akku:`); was jemand auf einem Gerät gewählt hat, geht dort vor.
„Neu“ und „Klassisch“ beachten diese Schlüssel nicht. In Dashboards, die du in YAML schreibst, gehören `"on"` und `"off"` in Anführungszeichen. Was Neo 3 zeigt: [Anleitung](anleitung.md#neo-3).

| Schlüssel | Vorgabe | Bedeutung |
|---|---|---|
| `picture` | `photo` | Bild vom Akku: `photo` (echtes Bild), `drawing` (Zeichnung), `symbol` oder `none` |
| `fill` | `origin` | Farbe der Füllung: `origin` (Herkunft) oder `plain` (einfarbig) |
| `level` | `tower` | Füllstand: `tower` (ganzer Turm) oder `module` (je Modul) |
| `numbers` | `off` | Modulnummern im Bild: `"off"` (nur bei einem auffälligen Modul) oder `"on"` |
| `cell_colors` | `deviation` | Zellen: `deviation` (Abstand zur Mitte), `range` (wie bisher), `gray` oder `"off"` |
| `control: group_by` | `stage` | Automatiken nach Wirkung (`stage`) oder nach Thema (`topic`) |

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
| `price_import`, `price_export` | aus dem Energie-Dashboard | feste Preise je kWh; gelten vor jedem Preis-Sensor (ab 1.80.0) |
| `price_import_entity`, `price_export_entity` | aus dem Energie-Dashboard | Preis-Sensoren |
| `forecast` | an | Solarprognose (aus dem Energie-Dashboard) in der Tagesansicht; `false` = aus |
| `forecast_compare` | – | `{ name, entities: [...] }` zweite Prognose mit Attribut `watts` (z. B. Open-Meteo Solar Forecast) |
| `start` | 2015-01-01 | frühester Tag der Statistik |
| `colors` | – | `{ pv, battery, grid, compare }` |
| `language` | `auto` | Sprache der Karte (siehe unten) |

Hinweise: 5-Minuten-Werte gibt es nur für die letzten Tage (so lange, wie HA den Verlauf aufhebt), davor
Stundenwerte. Ohne Netzbezug im Energie-Dashboard werden die Tage aus den Solar-Zählern gebildet.

**Preise:** aus den Energie-Einstellungen (Preis-Sensor mit Attribut `tarife` oder Festpreis, je Tag) oder
`price_import` / `price_export`. Bei **mehreren Netz-Zählern** mit verschiedenen Preisen (z. B. Hoch-/Niedertarif,
EDF Tempo) oder einem Bezugspreis-Sensor ohne `tarife` (z. B. Tibber, Nordpool) gilt ab 1.27.0 der **Bezugspreis je
Stunde**, genau wie in der Akku-Bilanz: Kosten ÷ kWh aus der Kosten-Statistik, die HA je Netz-Zähler führt (der Preis,
der damals galt), sonst der Stundenmittelwert des Preis-Sensors, sonst ab 1.80.6 eine Schätzung (siehe unten). Bei Zählern mit Festpreis gilt der heute eingetragene.
Netzkosten = Netzbezug jeder Stunde × Preis dieser Stunde; Ersparnis = (Verbrauch − Netzbezug) jeder Stunde × Preis
dieser Stunde + Einspeisung × Einspeisepreis (siehe unten). Lädt der Akku aus dem Netz, zählt diese Ladung also mit
dem Preis ihrer Stunde gegen die Ersparnis (ab 1.27.1; vorher mit dem Preis der Stunden mit eigenem Strom). Die Karte lädt die Stundenwerte im
Hintergrund nach (bis dahin steht „Strompreise je Stunde werden geladen …“ statt der Euro-Werte, in der neuen Ansicht
fehlen die Euro-Kacheln so lange); ein Hinweis unter der Grafik sagt, woher der Preis kommt (nur in den klassischen
Karten). Mit einem Zähler und `tarife` oder Festpreis rechnet die Karte wie bisher.

**Einspeisepreis, der sich ändert** (z. B. Börsenpreis, Sensor ohne `tarife`, mehrere Einspeise-Zähler): Ab 1.80.0 gilt auch hier der Preis der
Stunde, in PV-Statistik, PV-Auswertung Neo, Heatmap und Akku-Bilanz. Bis 1.79.x galt der Preis von jetzt für alle Tage, auch für vergangene.
- Der Preis kommt aus der **Vergütung**, die Home Assistant je Einspeise-Zähler aufzeichnet: Vergütung ÷ kWh. Die gibt es erst ab dem Tag, an dem
  du den Preis in den Energie-Einstellungen beim Netz eingetragen hast.
- Fehlt sie, gilt der Stundenmittelwert des Preis-Sensors, wenn er Langzeitstatistik hat (`state_class: measurement`).
- Fehlt beides, schätzen die Karten ab 1.80.6 (siehe unten). Genauer wird es für frühere Tage nur mit einer Liste in `tarife`.

**Stunden ohne aufgezeichneten Preis** (Bezug und Einspeisung, Preis-Sensor ohne `tarife`): Ab 1.80.6 gilt der übliche Preis derselben Uhrzeit
aus den nächsten ähnlichen Tagen, für die es einen gibt (Mo–Fr, Sa oder So). Bis 1.80.5 galt dort der Preis von genau jetzt. Wechselt der Preis
tagsüber, änderten alte Monate deshalb mit der Uhrzeit ihre Euro-Beträge. Alte Monate bleiben geschätzt, sie springen nur nicht mehr. Solange
Home Assistant noch gar keinen Preis aufgezeichnet hat, gilt weiter der von jetzt.

**Reihenfolge der Preise** (Bezug und Einspeisung, ab 1.80.0 in PV-Statistik und Akku-Bilanz gleich): zuerst der Festpreis der Karte, dann der
Preis-Sensor der Karte, dann die Energie-Einstellungen. Bis 1.79.x ging in der PV-Statistik ein Preis-Sensor dem Festpreis der Karte vor, auch der
aus den Energie-Einstellungen. Hast du beides, ändern sich dort die Euro-Werte.

**Einheit der Preis-Sensoren:** Die Karten rechnen in der HA-Währung je kWh, zum Beispiel €/kWh.
- **Einspeisung:** Steht der Sensor auf ct/kWh, EUR/MWh oder ct/MWh, rechnen die Karten um (ab 1.79.2; vorher galt die nackte Zahl). Fehlt die
  Einheit oder ist sie unbekannt, gilt die Zahl so, wie sie ist.
- **Bezug:** Am besten ist ein Sensor in €/kWh oder EUR/MWh. Der Preis kommt meist aus der Kosten-Statistik von Home Assistant, und die liest
  ct/kWh als €/kWh (gemessen mit 2026.12.3). Die Kosten sind dann 100-mal zu hoch. Die Karten stellen das ab 1.79.3 richtig, auch für frühere
  Tage; das Energie-Dashboard von Home Assistant zeigt weiter den falschen Betrag. Ob ein Tag zu hoch ist, erkennen sie am Stundenmittel des
  Preis-Sensors (`state_class: measurement`). Fehlt es, schätzen sie es am üblichen Preis. Das ist nur dann unsicher, wenn der Sensor früher in
  €/kWh stand und der Preis gerade weit unter dem üblichen liegt: Die alten, richtigen Tage können dann 100-mal zu niedrig erscheinen. Eine selbst angegebene Kosten-Statistik ändern sie nicht.
  Stellst du den Sensor später von ct/kWh auf €/kWh um, rechnet Home Assistant ab da richtig. Die Tage davor bleiben dann auch in den Karten
  100-mal zu hoch, denn die Karten sehen nur die heutige Einheit.
- **Attribut `tarife` und Festpreise:** immer je kWh in der HA-Währung, also 0,08 statt 8 ct.


**Netzladen:** Ersparnis = was der Strom des Hauses ohne Anlage gekostet hätte − was der Netzbezug kostet, + Einspeisung.
Strom, der aus dem Netz in den Akku geht, zählt deshalb als Netzbezug und nicht als Ersparnis, wenn er später aus dem
Akku kommt – wie in der Akku-Bilanz. Die Tagesansicht der neuen Ansicht rechnet ab 1.27.1 genauso wie die Balken und
die klassische Karte (vorher zeigte sie die Akku-Entladung voll als Ersparnis und nur den Netzbezug fürs Haus als
Netzkosten). Die laufende Stunde nimmt bei mehreren Netz-Zählern den Preis der Zähler, die gerade zählen. Die
MPPT-Heatmap zeigt jede Stunde für sich (kein Feld unter 0 €, sonst wäre die Farbskala nachts voller Minuswerte); ihre
Summe im Zeitraum und die Tagessumme ziehen die Netzladung aber ab 1.29.0 genauso ab (zum Preis ihrer Stunde, ein Tag
nie unter 0 €) und stimmen damit mit den Balken überein. Vorher lag ihre Ersparnis an Netzladetagen darüber.

**Autarkie:** (Verbrauch − Netzbezug) ÷ Verbrauch, nie unter 0 – ab 1.73.0 in jeder Ansicht gleich. Vorher zählte die
Tagesansicht der neuen Ansicht jede Akku-Entladung als eigenen Strom, auch wenn sie nachts aus dem Netz kam. Was heute aus dem
Netz in den Akku geht und erst morgen verbraucht wird, drückt die Autarkie heute und hebt sie morgen; über Wochen gleicht sich das
aus. Der Balken „Woher der Strom kam“ zeigt weiter, was im Haus ankam (Sonne, Akku, Netz). Ging Strom aus dem Netz in den
Akku, steht die Menge als Hinweis darunter, in der klassischen Karte unter der Grafik.

### Stundenmittelwert des Preis-Sensors einschalten

Home Assistant zeichnet Stundenmittelwerte nur auf, wenn der Sensor eine Zustandsklasse hat. Viele Preis-Integrationen setzen sie selbst. Bei einem
eigenen Template-Sensor stellst du sie ein: **Einstellungen → Geräte & Dienste → Helfer**, den Sensor öffnen, bei den Optionen **Zustandsklasse:
Messwert** (`measurement`) wählen, eine Maßeinheit wie EUR/kWh eintragen und die Geräteklasse leer lassen. In YAML heißt das `state_class: measurement`. Die Aufzeichnung beginnt ab
dann, frühere Stunden kommen nicht dazu. Ohne sie schätzen die Karten auch neue Stunden ganz ohne Netzbezug.

## MPPT-Heatmap (`custom:mppt-heatmap-card`)

Eine Zeile je Uhrzeit, eine Spalte je Tag, Farbe = Energie je Stunde und String (oder je kWp). Zeigt Ausrichtung,
Verschattung, Schnee und Ausfälle auf einen Blick. Umschaltbar auf Ersparnis/Kosten je Stunde (ganzes Haus).
Bei der Ersparnis ziehen Summe und Tagessumme die Netzladung des Akkus ab (siehe **Netzladen** oben); beim
Darüberfahren steht dann z. B. „Tag 1,45 € (Netzladung −1,34 €)“. Die Felder zeigen weiter jede Stunde für sich.

**Automatisch (Standard):** alle Solarquellen aus dem Energie-Dashboard, durchgezählt als MPPT 1, 2, 3 … über alle
Wechselrichter (bis 10 und mehr). Mehrere Wechselrichter werden erkannt (Gerät des Sensors) und als Gruppen gezeigt,
z. B. „WR 1 · Symo GEN24 10.0“ und „WR 2 · Symo GEN24 6.0“. Kommt ein Wechselrichter dazu, reicht es, seine
MPPT-Zähler im Energie-Dashboard als Solarquelle einzutragen. Oben blenden Chips einzelne Strings aus und ein.

**Namen** (ab 1.80.3): Hat eine Solarquelle im Energie-Dashboard einen eigenen **Anzeigenamen**, nimmt die Heatmap ihn. Das hilft bei langen
Sensornamen mit Gerät und Seriennummer. Das Feld gibt es erst in neueren Versionen von Home Assistant. Sonst heißt die Quelle „MPPT n“, wenn „mppt“ in der
Sensor-ID steht, oder wie der Sensor. `string_names` geht immer vor.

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
| `string_names` | Anzeigename aus dem Energie-Dashboard, sonst „MPPT n“ oder der Name des Sensors | Namen in der Reihenfolge des Energie-Dashboards (nur `auto`) |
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

Ersparnis/Kosten rechnen mit den Preisen wie die PV-Statistik: bei mehreren Netz-Zählern oder einem Bezugspreis-Sensor
ohne `tarife` mit dem Bezugspreis jeder Stunde (ab 1.27.0), sonst mit dem Tarif des Tages. Ein wechselnder Einspeisepreis gilt
ab 1.80.0 ebenso je Stunde. Einheiten wie dort.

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
