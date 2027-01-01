# Änderungen

## Alte Monate ändern ihre Euro-Beträge nicht mehr mit der Uhrzeit (Akku-Bilanz 0.6.9, PV-Statistik 0.8.8, MPPT-Heatmap 0.8.12) · Paket 1.80.6
Nach dem Update: Seite neu laden. Keine Blueprints zu aktualisieren, keine neuen Helfer. Betrifft nur Preis-Sensoren, die sich tagsüber ändern (z. B. Börsenpreis oder
günstige und teure Zeiten), ohne Liste in `tarife`. Mit Festpreis oder `tarife` ändert sich nichts.

- **Stunden ohne aufgezeichneten Preis:** Für sie galt der Preis von genau jetzt, für alle alten Stunden zugleich. Mit der Uhrzeit änderten sich so auch alte Monate. Jetzt
  gilt der übliche Preis derselben Uhrzeit aus den nächsten ähnlichen Tagen, für die es einen gibt. Das gilt für Bezug und Einspeisung, und die Karten sagen dazu, dass geschätzt ist.
- **Gab es zu einer Uhrzeit nie Netzbezug** (z. B. mittags mit PV), galt auch dort der Preis von jetzt. Jetzt gilt der übliche Preis der nächstgelegenen Uhrzeit.
- **Was Home Assistant aufgezeichnet hat,** bleibt unverändert. Hat es noch gar keinen Preis aufgezeichnet, gilt weiter der von jetzt.
- **Anleitung:** So zeichnet Home Assistant die Stundenmittelwerte eines eigenen Preis-Sensors auf (Zustandsklasse „Messwert“).

## Akku-Info sagt auch, wenn die BYD-Firmware aktuell ist (Akku-Zellen 0.58.2) · Paket 1.80.5
Nach dem Update: Seite neu laden. Keine Blueprints zu aktualisieren, keine neuen Helfer.

- **Akku-Info, Zeile „Firmware BMU / BMS“:** Mit eingeschalteter Firmware-Prüfung von byd_hvs stand dort nur etwas, wenn BYD eine neuere Fassung anbietet. War alles
  aktuell, sah es aus, als liefe die Prüfung nicht. Jetzt steht dort „laut BYD aktuell: BMU · BMS“. Das gilt nur, wenn die Auskunft von BYD höchstens 7 Tage alt ist.
- **Anleitung und Erklärtext** nennen die Gründe, warum in der Zeile nichts dabeisteht.

## Eigene Aktionen halten Laden & Halten nicht mehr auf, beschädigte Merker legen nichts mehr still, Tagesarchiv auch mit anders benannten Sensoren (neun Blueprints, Akku-Steuerung 0.65.1, Archiv-Skript 1.10.0, Importer 1.1.3) · Paket 1.80.4
Nach dem Update: **Blueprints aktualisieren** (Knopf „Paket“ in der Akku-Karte oder neu importieren): Laden & Halten, Akku-Steuerung, Lade-Bremse, Lade-Grenze,
Sanftes Netzladen, Reserve nachführen, Ausgleichs-Halten, Vollladen und Kalibrierhilfe. Keine neuen Helfer. Die Punkte zu Tagesarchiv und BMS-Log brauchen die
Begleit-Integration 1.6.4. An einer echten Anlage ist davon noch nichts gelaufen, geprüft ist es im Prüfstand und in einem Test-Home-Assistant.

- **Laden & Halten, eigene Aktionen:** Fehlte das Skript unter „Zusätzliche Aktionen nach dem Lösen der Entladesperre“ oder scheiterte es, endete das Halten über
  die Entladesperre nie, ohne Meldung. Jetzt laufen diese Aktionen ganz am Ende. Das Halten endet, die Meldung kommt, und der Fehler steht im
  Protokoll. Scheitert eine solche Aktion, wird sie nicht mehr alle 5 Minuten wiederholt.
- **Beschädigte Merker:** Ein von Hand veränderter Merker legte Lade-Bremse, Lade-Grenze, Sanftes Netzladen und Reserve nachführen still; bei der Lade-Bremse
  fehlte damit der Zellschutz. Jetzt gilt er als leer. Reserve nachführen leert ihn und schreibt ins Logbuch, dass die Reserve von vorher unbekannt ist.
- **Akku-Steuerung:** In der Nacht der Zeitumstellung stimmt die Höchstdauer. Vorher lag sie bis zu 1 Stunde daneben.
- **Reserve nachführen** pausierte dauerhaft, wenn die Entlade-Bremse kurz nach dem Lösen ausgeschaltet wurde. Jetzt endet die Pause nach etwa 30 Minuten.
- **Lade-Bremse:** War der Wechselrichter gerade nicht lesbar, als der Akku 10 Minuten nicht geladen hatte, konnte die Begrenzung lange stehen bleiben. Jetzt
  zählen die 10 Minuten danach neu.
- **Vollladen:** Ist der Akku-Modus kurz nicht lesbar, gilt das nicht mehr als Ende des Ladens. Der Zellschutz bleibt aktiv.
- **Ausgleichs-Halten:** Ein kurz nicht lesbares Ziel gilt nicht mehr als „von Hand geändert“. Der Abbruch bei zu hoher Zelle gilt auch ab 3,8 V.
- **Kalibrierhilfe:** Sie merkt sich den Eingriff jetzt, bevor sie den Wechselrichter umstellt. Lehnt er das Umstellen ab, versucht sie es nach 1 Stunde wieder.
- **Tagesarchiv, anders benannte Sensoren:** Hießen Ladestand und Leistung von byd_hvs anders als üblich, schrieb das Archiv Tage ohne diese Werte und meldete
  Erfolg. Jetzt findet die Integration sie über ihre Kennung und holt bis zu 9 Tage nach. Fehlt einer ganz, kommt eine Meldung. Das Skript meldet
  es auch, findet sie aber nicht selbst.
- **Tagesarchiv, beschädigte `index.json`:** Sie wurde durch eine neue ersetzt, und die Karte kannte nur noch die letzten Tage. Jetzt bricht der Lauf mit einer
  Meldung ab und überschreibt nichts. Ebenso beim Import alter Tage mit dem Skript.
- **Tagesarchiv:** Ein einzelner Wert `nan` in der Datenbank bricht den Lauf nicht mehr ab.
- **BMS-Log mit mehreren Türmen:** Stand derselbe Eintrag in zwei Türmen, hörte das Lesen beim zweiten zu früh auf. Jetzt fehlt dort nur dieser eine Eintrag.
- **BMS-Log:** Ein abgebrochener Lauf hinterlässt keine Lücke mehr, ein Eintrag mit Datum in der Zukunft lässt nicht mehr jeden Lauf das ganze Log lesen, und nach
  dem Neuladen der Integration endet ein laufendes Lesen zuverlässig. Berichtigt ist auch die Anleitung: Ein Lauf liest höchstens 500 Einträge je
  Turm, Älteres holt kein späterer Lauf nach.

## Heatmap: Ertrag, Ersparnis und Kosten springen beim Umschalten nicht mehr, kurze Namen aus dem Energie-Dashboard (PV-Auswertung Neo 0.13.6, MPPT-Heatmap 0.8.11) · Paket 1.80.3
Nach dem Update: Seite neu laden. Keine Blueprints zu aktualisieren, keine neuen Helfer, kein Neustart.

- **Heatmap, Ansicht „Neu“:** Beim Wechsel zwischen Ertrag und Ersparnis oder Kosten rutschten die Knöpfe in eine andere Zeile: am Handy schon bei kurzen
  Namen der PV-Quellen, am Computer bei langen. Jetzt bleiben sie an ihrem Platz. Reicht der Platz nicht, steht die Auswahl der Quellen darunter. Wo bisher alles in
  eine Zeile passte, sieht es aus wie vorher.
- **Namen der PV-Quellen, Ansicht „Neu“ und „Klassisch“:** Hat eine Solarquelle im Energie-Dashboard einen eigenen Anzeigenamen, nimmt die Heatmap ihn statt
  „MPPT n“ oder des Sensornamens. Das Feld gibt es erst in neueren Versionen von Home Assistant. `string_names` geht weiter vor, und `kwp` oder
  `kwp_until` nach dem bisherigen Namen gelten weiter.

## Fenster „Paket“ unter 2.0: Blueprints „noch gebraucht“, solange Automationen daraus an sind (Akku-Zellen 0.58.1) · Paket 1.80.2
Nach dem Update: Seite neu laden. Keine Blueprints zu aktualisieren, keine neuen Helfer, kein Neustart.

- **Knopf „Paket“ unter 2.0 (BYD HVS/HVM Manager):** Bei den Blueprints stand immer „nicht gebraucht – BYD HVS/HVM Manager steuert selbst“. Nach
  dem Umzug steuern aber weiter deine Automationen, bis du umstellst. Jetzt steht dort, ob noch welche an sind: „noch gebraucht – 3 Automationen
  daraus sind an“ oder „nicht in Gebrauch“. Die Zeile bleibt grau, ohne Punkt am Knopf. Sichtbar ist das nur für Admins. Ohne 2.0 ändert sich nichts.
  Hast du dieses Paket nach dem Umzug schon entfernt, kommt die Karte aus 2.0 und zeigt das erst, wenn 2.0 die neue Fassung mitbringt.
- **Anleitung, „Wenn etwas nicht klappt“:** Neu ist, was du tun kannst, wenn der Akku auf Ping antwortet, byd_hvs ihn aber nicht erreicht.

## Namen in der PV-Statistik nur noch als Text, „Rückstand je Modul“ auch nach dem Ausbau eines Moduls (PV-Statistik 0.8.7) · Paket 1.80.1
Nach dem Update: Seite neu laden. Keine Blueprints zu aktualisieren, keine neuen Helfer, kein Neustart.

- **PV-Statistik, eigene Namen:** Was du bei `forecast_name` und bei `name` unter `forecast_compare` einträgst, landete ungeprüft im Aufbau der Seite. Mit Zeichen
  wie `<` konnte das die Anzeige stören oder fremden Code ausführen. Jetzt ist es immer nur Text, ebenso die Währung. Bei gewöhnlichen Namen
  sieht alles aus wie vorher.
- **„Rückstand je Modul“ nach dem Ausbau eines Moduls:** Der Sensor lieferte für den ganzen Turm nichts mehr, solange Home Assistant den Sensor des
  ausgebauten Moduls noch kannte. Jetzt lernt er etwa einen Tag nach dem Ausbau von selbst neu, nur aus Werten danach. Fällt ein Modul-Sensor nur
  aus, bleibt das Gelernte. Braucht die Begleit-Integration 1.6.3.

## Einspeisepreis je Stunde, Akku-Bilanz richtig bei mehreren Akkus, Reste bei Laden & Halten, Akku-Steuerung und „Alles zurücksetzen“ behoben, Kapazität auch bei fast leerem Akku (drei Blueprints, Akku-Bilanz 0.6.8, PV-Statistik 0.8.6, MPPT-Heatmap 0.8.10, Akku-Steuerung 0.65.0, Akku-Zellen 0.58.0, PV-Auswertung Neo 3 0.5.9) · Paket 1.80.0
Nach dem Update: Seite neu laden, dann **Blueprints aktualisieren** (Akku-Steuerung → „Blueprints aktualisieren“) für „Akku-Steuerung“ und „Laden &
Halten“. Bei der „Kalibrierhilfe“ ist nur der Text neu. Keine neuen Helfer, kein Neustart. Am besten nicht, während geladen, entladen oder gehalten wird.

- **Einspeisepreis, der sich ändert (z. B. Börsenpreis):** Bisher galt der Preis von jetzt für alle Tage, auch rückwirkend. Jetzt rechnen Akku-Bilanz,
  PV-Statistik und MPPT-Heatmap jede Stunde mit ihrem Preis, wie schon beim Bezug. Stunden ganz ohne Einspeisung kennen ihren Preis nur, wenn der
  Preis-Sensor eine Statistik hat, sonst wird er geschätzt. Mit fester Vergütung oder Tariftabelle bleibt alles gleich.
- **Reihenfolge der Preise, bitte beachten:** In der PV-Statistik ging der Preis-Sensor vor, in der Akku-Bilanz der Festpreis der Karte. Jetzt gilt
  überall: zuerst der Festpreis der Karte, dann der Sensor der Karte, dann die Energie-Einstellungen. Hast du in der PV-Statistik einen Festpreis
  eingetragen und auch einen Preis-Sensor (in der Karte oder in den Energie-Einstellungen), stehen dort nach dem Update andere Euro-Werte.
- **Mehrere Akkus (Akku-Bilanz):** Der „Lebenslauf“ teilte den Durchsatz aller Akkus durch die Größe des BYD und zeigte zu viele Vollzyklen. Jetzt
  nimmt er die Zahl aus dem BYD selbst („nur der BYD“), sonst steht dort „–“. In allen drei Reitern steht dabei, wenn mehrere Akkus zusammengezählt sind.
- **Laden & Halten ohne Netzladen:** Stand der Akku beim Start fast genau auf der Reserve, hob die Automation die Reserve später einmal bis zum
  Ladestand an. Jetzt bleibt sie auf dem Stand vom Beginn. Der Helfer „Reserve vorher“ steht dann zum Beispiel auf 50,4 statt 50; das ist so gewollt.
- **Laden & Halten, gescheiterter Start:** Ließ sich danach auch die Reserve nicht zurückstellen, folgte eine zweite Warnung („Beendet …“). In der
  Seitenleiste ersetzte sie die erste, und der eigentliche Grund war weg. Außerdem beendete die Automation ein inzwischen selbst gestartetes „Laden aus Netz“.
  Jetzt bleibt es bei der ersten Warnung mit dem Grund, und dein Laden läuft weiter.
- **Akku-Steuerung, gleich nach „Entladen“:** Begrenzte in den Sekunden danach eine andere Automation über den Steuermodus (Lade-Bremse, Lade-Grenze,
  Kalibrierhilfe, „Spitzen kappen ohne Web-Zugang“), hob die Akku-Steuerung das einmal wieder auf. Jetzt bleibt die Begrenzung stehen.
- **Alles zurücksetzen:** Was du währenddessen wieder einschaltest oder neu startest, bleibt jetzt und wird am Ende genannt. Bisher konnte es nach
  5 Minuten beendet werden. Greift im selben Moment eine andere Funktion ein, ruft die Karte das Rücksetz-Skript nicht mehr auf. Das Ergebnis steht
  auch nach dem Neuladen der Seite noch da, 30 Minuten lang.
- **Spitzen kappen ohne Web-Zugang (experimentell):** Antwortete Home Assistant beim Einschalten nie, blieb der Schalter bis zum Neuladen gesperrt; jetzt
  ist er nach spätestens 30 Sekunden je Schritt wieder frei. Bei zwei Karten auf einer Seite fragt auch die zweite vor „Aktiv“ mit dem richtigen Text.
- **Kapazität, auch wenn der Akku nur fast leer wird (Akku-Zellen):** Beendet zum Beispiel die Entlade-Bremse das Entladen, gab es nie eine neue
  Zeile. Jetzt zählt „fast leer“ (tiefste Zelle ≤ 3,05 V) als ungefähre Messung, mit „≈“ und hohlem Punkt im Diagramm. Der Wert ist meist etwas zu
  klein. Genaue Messungen, der Sensor „Nutzbare Kapazität“ und die Frühwarnung bleiben, wie sie sind. Braucht die Begleit-Integration 1.6.2 oder
  das Archiv-Skript 1.9.0.
- **Kapazität, keine neue Zeile:** Liegt die letzte genaue Messung mehr als 7 Tage zurück, sagt das Fenster, wann der Akku zuletzt ganz leer und
  zuletzt voll war und woran es liegt.
- **Kalibrierhilfe bei der HVM, bitte prüfen:** Karte, Blueprint und Anleitung rieten bei „Durchgang fertig unter“ für die HVM zu 3,17 V. Damit kann ein
  Durchgang als fertig zählen, bevor die tiefste Zelle den untersten Punkt bei 3,15 V erreicht. Jetzt steht überall 3,14 V, wie bei der HVS. Hast du
  bei einer HVM 3,17 V eingetragen, stelle es auf 3,14 V. Die Vorgabe war schon immer 3,14 V. An einer HVM ist die Kalibrierhilfe nicht getestet.
- **Vollladen mit 2.0, das nur erinnert:** Kann 2.0 mit deinem Wechselrichter nicht selbst voll laden, sagt die Akku-Steuerung auch bei „Aktiv“
  „erinnert nur, lädt nicht“. Wirkt ab 2.0.0b27 und nur für Admins; sonst ändert sich nichts. Stand die Stufe auf „Aus“, spricht die Rückfrage vor
  „Aktiv“ noch vom Laden aus dem Netz.
- **PV-Auswertung Neo 3, Steuerung:** „Vollladen“ mit „Nur erinnern“ steht jetzt in einer eigenen Gruppe statt unter „Beobachten“, mit der Uhrzeit der
  nächsten Erinnerung, wenn eine ansteht.
- **Archiv-Skript 1.9.0 (nur ohne die Begleit-Integration):** Nach dem Ausbau eines Akku-Moduls schrieb es ab dem zweiten Tag keine Tage mehr. Und mit
  Home Assistant auf °F standen falsche Temperaturen im Archiv. Beides behoben; mit der Begleit-Integration hilft dort Version 1.6.2.
- **BMS-Log, Uhr des Akkus gestellt:** Ältere Einträge, die erst danach gelesen wurden, bekamen eine falsche Uhrzeit. Das ist behoben, im Skript
  dieses Pakets und in der Begleit-Integration 1.6.2. Schon gespeicherte Einträge bleiben, wie sie sind.
- **BMS-Log-Skript auf dem eigenen Rechner:** Fehlen dort die Zeitzonendaten (unter Windows möglich), sagt es jetzt, was zu tun ist. Bisher brach es mit
  einer langen Fehlermeldung ab.

## Unter 2.0 zeigt die Karte „Spitzen kappen ohne Web-Zugang“ und kennt den richtigen Wechselrichter, „Aktivität“ statt „Logbuch“ (Akku-Steuerung 0.64.0, Akku-Zellen 0.57.1) · Paket 1.79.7
Nach dem Update: Seite neu laden. Keine neuen Blueprints, keine neuen Helfer, kein Neustart. Die ersten drei Punkte wirken nur zusammen mit
2.0.0b26 oder neuer. Mit einer älteren 2.0 und ohne 2.0 ändert sich dort nichts.

- **Spitzen kappen ohne Web-Zugang, mit 2.0 (experimentell):** Bisher blendete die Karte die Funktion unter 2.0 ganz aus. Jetzt zeigt sie, ob sie in
  2.0 eingeschaltet ist, wie hoch der Vorrat ist und ob gerade gesperrt oder eine Spitze gedeckt wird. Schalter und Vorrat änderst du im Dialog von
  2.0, Obergrenze und Monate weiter in der Karte. **Achtung:** Die Stufe „Lastspitzen“ in der Karte gilt auch für diese Funktion. Steht sie auf
  „Aktiv“ und die Funktion in 2.0 ebenfalls, sperrt 2.0 das Entladen wirklich. Die Karte sagt das jetzt dazu und fragt vor „Aktiv“ nach.
- **Fehlender Helfer, mit 2.0:** Ohne den Helfer für diese Funktion lässt sie sich in 2.0 nicht einschalten. Die Karte bietet ihn jetzt zum Anlegen an.
- **Zurücksetzen mit mehreren Wechselrichtern, mit 2.0:** Die Karte nimmt den Speicher-Steuermodus, der im Dialog „Akku-Steuerung“ von 2.0 steht. Bisher
  musstest du ihn bei zwei Wechselrichtern von Hand umstellen. Ist dort auch ein Skript eingetragen, läuft es 3 Sekunden nach „auto“, wie in 2.0
  selbst, und die Rückfrage nennt es. Fehlt der eingetragene Steuermodus, stellt die Karte keinen anderen um.
- **„Aktivität“ statt „Logbuch“:** Neuere Home Assistant nennen das Logbuch „Aktivität“. Die Karte verwendet jetzt den Namen, den dein Home Assistant in
  der Seitenleiste zeigt, in allen zwölf Sprachen. Die Meldungen der Automationen sind unverändert.
- **Kroatisch:** Für „Ausgleich“ steht jetzt überall dasselbe Wort (uravnoteženje), in beiden Karten und bei neu angelegten Helfern. Vorhandene Helfer
  behalten ihren Namen.

## Entlade-Bremse bremst auch nach dem Umstellen der Reserve weiter, Akku-Karte sagt, wenn sie mehrere Akkus zusammenzählt (drei Blueprints, Akku-Zellen 0.57.0, Akku-Steuerung 0.63.5, Reiter 0.3.2) · Paket 1.79.6
Nach dem Update: Seite neu laden, dann **Blueprints aktualisieren** (Akku-Steuerung → „Blueprints aktualisieren“) für „Entlade-Bremse“, „Lastspitzen“
und „Sanftes Netzladen“. Keine neuen Helfer, kein Neustart. Am besten nicht, während aus dem Netz geladen wird oder die Entlade-Bremse gerade
eingreift. Mit nur einem Akku in den Energie-Einstellungen sieht die Akku-Karte aus wie bisher.

- **Entlade-Bremse, Reserve umgestellt:** Hat jemand die Notstromreserve geändert, während die Bremse hielt, bremste sie bis zum nächsten Laden nicht
  mehr, auch wenn die schwache Zelle wieder zu tief sank. Jetzt gilt der neue Wert als Ausgangswert, und bei tiefer Zelle greift sie nach 1 bis
  11 Minuten neu ein. Am Ende stellt sie auf den neuen Wert zurück. Willst du trotzdem weiter entladen, stelle die Stufe auf „Aus“ oder „Beobachten“.
- **Lastspitzen, Absturz von Home Assistant:** Home Assistant merkt sich Helfer nur alle 15 Minuten. Stürzte es kurz nach einer neuen Monatsspitze ab,
  war sie weg. Jetzt wird jede neue Monatsspitze sofort gesichert.
- **Sanftes Netzladen, Wechselrichter kurz weg:** War der Wechselrichter während der Ladung kurz nicht erreichbar oder startete Home Assistant neu,
  vergaß die Automation die erreichte Stufe. Danach gab „Aus“ die Leistung nicht mehr zurück, und eine neu geschriebene höhere Leistung blieb stehen.
  Jetzt gilt die Stufe weiter bis zum Ende der Ladung.
- **Mehrere Akkus in den Energie-Einstellungen (Akku-Zellen):** „rein / raus“ und „Wirkungsgrad“ zählten alle Akkus zusammen, ohne es zu sagen. Jetzt
  steht „2 Akkus zusammen“ darunter, die Erklärung nennt den Weg zur Auswahl. Dasselbe steht in „Akku-Info“, im Zustandsbericht und bei „Zyklen“.
- **Neu im Karten-Editor, „Energiezähler dieses Akkus“:** Unter „Weitere Einstellungen“ wählst du die zwei Zähler dieses Akkus, dann gelten beide Kacheln,
  „Zyklen“ und die Zwangsnachladungen nur für ihn. Bisher ging das nur in der YAML (`battery:`), und die Zwangsnachladungen beachteten es nicht.
- **Kein falscher Alarm mehr bei mehreren Akkus:** Die Karte verglich die Summe aller Akkus mit der Größe des BYD und konnte dadurch „Statistik prüfen“
  melden, obwohl alles stimmte. Jetzt rechnet sie bei jedem weiteren Akku mit bis zu 100 kWh mehr.
- **Richtige Herkunft:** Hattest du eigene Zähler eingetragen, stand trotzdem „Energie-Einstellungen“ dabei. Jetzt steht dort „in der Karte gewählt“.
- **Anleitung:** Neu steht dort, wo du deaktivierte Sensoren wie „Tower 1 Balancing Status“ findest, wenn sie in der Entitäten-Liste fehlen.
- **Reiter-Karte (`reiter-card`), Sicherheit:** Das Symbol eines Reiters (`icon:`) kam ungeprüft aus der Dashboard-Konfiguration in die Seite. Stand
  dort HTML statt eines Symbolnamens, etwa aus einem fremden, ungeprüft übernommenen Dashboard, führte der Browser enthaltenen Code aus. Jetzt gilt der
  Wert nur noch als Symbolname. Normale Symbole sehen aus wie bisher, an deiner Konfiguration ändert sich nichts.

## Beschädigter Merker stoppt keine anderen Automationen mehr, Einspeisen behält deine Pause, drei neue Hinweise (sieben Blueprints, Akku-Steuerung 0.63.4, Akku-Zellen 0.56.0) · Paket 1.79.5
Nach dem Update: Seite neu laden, dann **Blueprints aktualisieren** (Akku-Steuerung → „Blueprints aktualisieren“) für „Zeitplan“, „Winter-Schonung“,
„Ausgleichs-Halten“, „Spitzen kappen und Einspeisen“, „Akku-Steuerung“, „Kalibrierhilfe“ und „Ladesperre“. Keine neuen Helfer, kein Neustart. Am
besten nicht, während aus dem Netz geladen wird oder eine der sieben gerade eingreift.

- **Zeitplan, Winter-Schonung und Ausgleichs-Halten:** Alle drei lesen den Merker des Vollladens, damit sie ihm nicht in die Quere kommen. Stand darin
  kein gültiger Text, weil ihn jemand von Hand oder eine fremde Automation geändert hatte, brachen sie ab: Das Zeitfenster fiel aus, Winter-Schonung und
  Ausgleichs-Halten taten nichts mehr. Jetzt gilt ein solcher Merker als leer. Im normalen Betrieb kommt das nicht vor.
- **Einspeisen, von Hand beendet:** Stellst du während des Einspeisens den Eigenverbrauch von Hand um, pausiert die Automation. Fiel danach der Sensor
  der Vorhersage kurz aus oder sank er unter die Grenze, vergaß sie die Pause und speiste wieder ein. Jetzt gilt die Pause bis zum Ende des
  Zeitfensters. Stufe neu einschalten setzt wie bisher fort.
- **Lastspitzen, nur „Spitzen kappen“:** Fehlte die Automation „Lastspitzen“ oder war sie aus, stand dort „schaltet nichts“, obwohl gekappt wurde. Jetzt
  steht dort „Monatsspitzen nicht gezählt“, denn nur das fehlt dann.
- **Lade-Grenze:** Ist das Entladen gesperrt, nannte die Statuszeile immer „Laden & Halten“ als Grund, auch wenn „Spitzen kappen ohne Web-Zugang“ oder du
  selbst gesperrt hattest. Jetzt nennt sie es nur, wenn es stimmt.
- **Stufen und Werte überstehen einen Absturz (Karte):** Home Assistant merkt sich Helfer nur alle 15 Minuten. Stürzte es kurz nach einer Änderung in der
  Karte ab, war die eben gewählte Stufe wieder die alte. Jetzt sichert die Karte 5 Sekunden nach der letzten Änderung und beim Verlassen der Seite. Kurz
  nach einem Wechsel von Akku-Modus oder Laden & Halten wartet sie damit bis zu 4 Minuten.
- **Ladesperre („Modul nachrüsten“), Neustart kurz nach dem Ende:** Hast du Laden & Halten innerhalb von 15 Sekunden nach dem Ende neu gestartet, erbte
  der neue Lauf die Ladesperre, und der Akku lud nicht. Hast du in dieser Zeit „Modul nachrüsten“ neu gestartet, konnten Ziel und Ladesperre
  verloren gehen. Jetzt gilt nur noch, was du für den neuen Lauf wählst.
- **Ladesperre bleibt nicht mehr hängen:** Kam der Befehl zum Sperren verspätet am Wechselrichter an und startete Home Assistant gleich nach dem Ende
  neu, blieb das Laden ohne Meldung gesperrt. Jetzt löst die Automation es nach dem Neustart von selbst, spätestens nach etwa 6 Minuten.
- **Neuer Hinweis, vergessene Entladesperre (Akku-Steuerung):** Steht der Akku-Modus auf „Automatik“ und ist das Entladen seit 6 Stunden gesperrt, ohne
  dass Laden & Halten oder „Spitzen kappen ohne Web-Zugang“ dahintersteht, kommt einmal eine Meldung. Gelöst wird die Sperre nicht, sie kann gewollt sein,
  etwa während das Auto lädt. Im Handbetrieb kommt nichts.
- **Neuer Hinweis, Entladeleistung nicht angenommen (Kalibrierhilfe):** Nahm der Wechselrichter die Leistung nicht an, entlud der Akku ohne diese Grenze,
  und das stand nur im Protokoll. Jetzt kommt nach gut 10 Minuten einmal eine Meldung. Gelöst wird wie bisher spätestens am Ende des Zeitfensters. Wer unter
  „Meldung nach einem vollständigen Durchgang und bei Fehlern“ eigene Aktionen hat: Sie laufen jetzt auch hier, mit `anlass` „fehler“ statt „ende“.
- **Neuer Hinweis, fremder Zielwert (Spitzen kappen und Einspeisen):** Steht im Eigenverbrauch schon ein eigener Zielwert, tun beide nichts. Das zeigte nur
  die Karte. Jetzt kommt nach 10 Minuten einmal eine Meldung.
- **Neuere Firmware von BYD (Akku-Info):** Ist in byd_hvs (ab 0.5.0) die Firmware-Prüfung eingeschaltet und bietet BYD eine neuere an, steht das jetzt in
  der Zeile „Firmware BMU / BMS“, dazu ein Satz zum Einspielen. Ab Werk ist die Prüfung aus, dann bleibt alles wie bisher. Einschalten: siehe
  Anleitung, „Neuere Firmware von BYD anzeigen“.
- **Dauerverlust, klarerer Text (Rückstand je Modul):** Statt „lernt, Tag 6/21“ steht dort „lernt, Messungen über 6 von 21 Tagen“. Gezählt werden die Tage
  zwischen den Messungen, nicht die Kalendertage. Der Erklärtext nennt jetzt auch die letzte Messung. Gerechnet wird wie bisher.

## Vollladen und Entlade-Bremse lassen keine verstellten Werte zurück, vier Karten sagen, wenn das Energie-Dashboard leer ist (Akku-Bilanz 0.6.7, PV-Statistik 0.8.5, MPPT-Heatmap 0.8.9, Sonnen-Vorschau 0.4.5, Ansicht „Neu“ 0.13.5, Akku-Steuerung 0.63.2, zwei Blueprints) · Paket 1.79.4
Nach dem Update: Seite neu laden, dann **Blueprints aktualisieren** (Akku-Steuerung → „Blueprints aktualisieren“) für „Vollladen“ und „Entlade-Bremse“.
Keine neuen Helfer, kein Neustart. Am besten nicht, während eine der beiden gerade eingreift.

- **Vollladen, Start klappt nicht:** Nahm ein Helfer seinen Wert nicht an, meldete das Vollladen „nicht gestartet“, ließ aber das Ziel auf 100 % und die
  eigene Leistung und Höchstdauer stehen. Der nächste Versuch hielt diese Werte dann für deine. Jetzt stellt es alles zurück, bevor es das meldet.
  Sind die drei Werte gerade nicht lesbar oder fehlt der Helfer „Akku Vollladen Merker“, startet es gar nicht erst und sagt es dir.
- **Vollladen, Zurückstellen am Ende klappt nicht:** War ein Helfer in diesem Moment nicht lesbar, blieb zum Beispiel das Ziel auf 100 %, und die Meldung
  sagte trotzdem „wieder wie vorher“. Jetzt nennt sie, was noch fehlt, und das Vollladen versucht es alle 10 Minuten wieder, höchstens 12 Stunden lang.
  Was du inzwischen selbst verstellt hast, bleibt. Dasselbe gilt, wenn Home Assistant mittendrin neu startet.
- **Vollladen, Zelle schon vorher zu hoch:** Lag die höchste Zelle schon beim Start über der Bremsspannung (Vorgabe 3,45 V), senkte das Vollladen die
  Leistung nicht, und über der Abbruchspannung (Vorgabe 3,70 V) brach es nicht ab. Das BMS schützt die Zellen in jedem Fall selbst. Jetzt greift beides
  nach etwa zwei Minuten.
- **Entlade-Bremse ohne Merker:** Fehlte der Helfer „Akku Entlade-Bremse Merker“ oder war er zu kurz, hob sie die Notstromreserve an und stellte sie nie
  zurück. Jetzt greift sie dann nicht ein und schreibt den Grund ins Logbuch. Geht der Merker erst während eines Eingriffs verloren, löst sie sich
  trotzdem, kennt den alten Wert aber nicht: Dann steht im Logbuch, dass du die Reserve von Hand einstellen musst.
- **Sonnen-Vorschau, PV-Statistik, MPPT-Heatmap und Akku-Bilanz ohne Energie-Dashboard:** Sie zeigten nur einen Ladefehler. Jetzt sagen sie, dass das
  Energie-Dashboard noch leer ist, und Administratoren kommen mit einem Klick zu den Energie-Einstellungen. Das gilt auch in der Ansicht „Neu“.
- **PV-Statistik und MPPT-Heatmap ohne passende Quelle:** Den Ladefehler gab es auch, wenn für die Karte kein Zähler eingetragen war, bei der Heatmap etwa
  nur ein Akku. Auch das ist behoben.

## Bezugspreis in ct/kWh zählt richtig, auch wenn Home Assistant sich verrechnet (Akku-Bilanz 0.6.6, PV-Statistik 0.8.4, MPPT-Heatmap 0.8.8) · Paket 1.79.3
Nach dem Update: nur die Seite neu laden. Keine Blueprints, keine neuen Helfer, kein Neustart. Es betrifft dich nur, wenn dein Bezugspreis-Sensor in
ct/kWh steht (oder ungewöhnlich geschrieben ist, etwa „EUR / MWh“ mit Leerzeichen) und keine Tariftabelle hat.

- **Bezugspreis-Sensor in ct/kWh:** Home Assistant liest ct/kWh als €/kWh und führt die Kosten dadurch 100-mal zu hoch. Akku-Bilanz, PV-Statistik,
  MPPT-Heatmap und PV-Auswertung haben das übernommen: gesparter Netzbezug, Netzkosten und Ersparnis waren viel zu hoch. Jetzt stellen die Karten es
  richtig, auch für frühere Tage.
- **Sensor früher in €/kWh, heute in ct/kWh:** Die Tage von damals stimmen schon und bleiben so, wenn Home Assistant zum Preis-Sensor Stundenmittel
  speichert (`state_class: measurement`). Ohne Stundenmittel schätzen die Karten es am üblichen Preis. Das kann danebenliegen, wenn der Preis gerade
  weit unter dem üblichen liegt; dann erscheinen diese alten Tage 100-mal zu niedrig.
- **Unterschied zum Energie-Dashboard:** Das Dashboard von Home Assistant zeigt weiter den 100-fachen Betrag. Am besten ist deshalb weiterhin ein Sensor
  in €/kWh. Nach so einer Umstellung bleiben die Tage davor allerdings auch in den Karten zu hoch.
- Sensoren in €/kWh und EUR/MWh, Tariftabellen, Festpreise und eine selbst angegebene Kosten-Statistik ergeben dasselbe wie bisher.

## Einspeisepreis in ct/kWh und EUR/MWh zählt richtig, Fenster „Paket“ in Neo 3 lässt sich bedienen (Akku-Bilanz 0.6.5, PV-Statistik 0.8.3, MPPT-Heatmap 0.8.7, Neo 3 0.5.8) · Paket 1.79.2
Nach dem Update: nur die Seite neu laden. Keine Blueprints, keine neuen Helfer, kein Neustart.

- **Einspeisepreis-Sensor in ct/kWh oder EUR/MWh:** Akku-Bilanz, PV-Statistik, MPPT-Heatmap und PV-Auswertung nahmen den Preis eines Sensors
  ohne Attribut `tarife` als Betrag je kWh, egal welche Einheit er hatte. Aus 79,97 EUR/MWh wurden 79,97 € je kWh, aus 8 ct/kWh 8 €. Erlös,
  Ersparnis und entgangene Einspeisung waren dadurch viel zu hoch. Jetzt rechnen die Karten um, auch für frühere Tage. Sensoren in €/kWh,
  Festpreise und Tariftabellen ergeben dasselbe wie bisher. Wie bisher gilt der aktuelle Einspeisepreis für alle Tage, wenn der Sensor keine
  Tariftabelle hat.
- **Bezugspreis-Sensor:** Dasselbe gilt für Stunden, für die nur der aktuelle Preis bekannt ist. Meist kommt der Bezugspreis aber aus der
  Kosten-Statistik von Home Assistant. Die rechnet EUR/MWh richtig um, liest ct/kWh aber als €/kWh. Nimm dafür deshalb einen Sensor in €/kWh.
- **PV-Auswertung Neo 3, Steuerung:** Das Fenster „Paket“ ging auf, nahm aber weder Klick noch Finger an. ✕ schloss es nicht, es half nur Esc oder „Zurück“.
  Jetzt lässt es sich bedienen. Außerdem nennt der Hinweis bei fehlenden Zählern den richtigen Menüweg zu den PV-Modulen.
- **Anleitung, Begleit-Integration hinzufügen:** Wählt man im letzten Fenster einen Bereich, benennt Home Assistant die Sensoren um
  (`sensor.keller_byd_hvs_hvm_logger_…`), und Entlade-Bremse, Ausgleichs-Halten, Wochenbericht und Frühwarnung finden sie nicht unter dem
  vorgeschlagenen Namen. Die Anleitung sagt jetzt, wie du das vermeidest und wie du die alten Namen zurückholst. Gilt auch beim Umzug auf 2.0.
- **Begleit-Integration 1.6.1** (schon veröffentlicht, ein eigenes Update): „Rückstand je Modul“ (experimentell) lässt eine Ladung, die zu weit oben
  begonnen hat, auch dann weg, wenn der Strom später kurz einbricht. Bisher konnte sie zählen, und der Rückstand kam zu klein heraus.

## Lade-Bremse greift nach dem Netzladen wieder gleich ein (Akku-Steuerung 0.63.1, Akku-Zellen 0.55.1, drei Blueprints) · Paket 1.79.1
Nach dem Update: Seite neu laden, dann **Blueprints aktualisieren** (Akku-Steuerung → „Blueprints aktualisieren“) für „Akku-Steuerung“, „Lade-Bremse“ und
„Laden & Halten“. Keine neuen Helfer, kein Neustart. Am besten nicht, während „Laden aus Netz“ oder Laden & Halten läuft.

- **Akku-Steuerung, Ende von „Laden aus Netz“ oder „Entladen“:** Mit 1.79.0 konnte der Wechselrichter sein „auto“ erst bekommen, nachdem die
  Lade-Bremse schon begrenzt hatte. Das hob die Begrenzung wieder auf, bis die Bremse nach etwa einer halben Minute noch einmal eingriff.
  Es betraf dich nur, wenn beim Ende des Ladens die Zellspannung schon hoch war und die PV weiterlud. Jetzt kommt „auto“ wieder zuerst.
  Der Stand wird weiterhin gleich gesichert, nur unmittelbar danach statt davor. Und bestätigt der Wechselrichter „auto“ erst verspätet,
  schickt die Akku-Steuerung kein zweites hinterher, wenn die Lade-Bremse inzwischen begrenzt.
- **Lade-Bremse, zweite Absicherung dazu:** Endet „Laden aus Netz“ oder „Entladen“, wartet sie jetzt selbst, bis der Wechselrichter
  umgestellt ist, höchstens 10 Sekunden. Erst dann begrenzt sie.
- **Laden & Halten, alte Reserve nach einem gescheiterten Start:** Schaltest du es beim Nachladen aus und gleich wieder ein und der neue Start
  klappt nicht (Ladestand nicht lesbar oder „Halten bis“ nicht in der Zukunft), blieb die Notstromreserve in seltenen Fällen bis zu
  15 Minuten oben. Der Akku entlud sich so lange nicht. Jetzt steht sie gleich wieder auf dem alten Wert, und es kommt eine Meldung statt zwei.
- **Fenster „Paket“ unter 2.0:** Karten, die noch einzeln unter Ressourcen stehen, waren dort orange als „mehrfach geladen“. Das ist kein Fehler,
  weil 2.0 die Karten selbst mitbringt. Jetzt sind sie grau, und ein Hinweis nennt die Einträge, die du löschen kannst. Verdeckt eine ältere
  einzelne Karte die von 2.0, bleibt sie orange.
- **Englische Vorlage von Laden & Halten:** Drei Meldungen schrieben das Datum deutsch („02.12.“ statt „02 Dec“).

## Steuerung übersteht kurze Sensor-Ausfälle und holt Verpasstes nach (Akku-Steuerung 0.63.0, Akku-Zellen 0.55.0, 16 Blueprints, ein neuer) · Paket 1.79.0
Nach dem Update: Seite neu laden, dann **Blueprints aktualisieren** (Akku-Steuerung → „Blueprints aktualisieren“). Diesmal betrifft es alle außer
Wochenbericht, Zellwarnung und Frühwarnung. Kein Neustart. Einen neuen Helfer brauchst du nur für „Spitzen kappen ohne Web-Zugang“.
Am besten nicht, während eine der Automationen gerade eingreift.

- **Kurze Ausfälle der BYD-Sensoren:** Ab byd_hvs 0.9.0 sind nach jeder fehlgeschlagenen Abfrage alle BYD-Sensoren bis zur nächsten
  Abfrage „nicht verfügbar“: bei 30 Sekunden Abstand rund 20 bis 40 Sekunden, bei der Vorgabe von byd_hvs gut 10 Minuten. Einige Automationen werteten das als leeren Akku
  oder als erledigt. Betroffen war vor allem, wer den Ladestand vom BYD-Sensor nimmt und nicht vom Wechselrichter. Jetzt gilt bis zu
  15 Minuten lang: Was läuft, läuft weiter, und nichts Neues beginnt. Danach gilt wie bisher „nicht lesbar“.
  - Lade-Grenze: Sie löste sich und begann gleich wieder.
  - Spitzen kappen und Einspeisen: Beides endete mitten in der Spitze oder im Zeitfenster.
  - Sanftes Netzladen mit „Leistung je Turm“: Bei mehreren Türmen fiel die Leistung auf die für einen Turm und blieb bis zum Ende dort.
  - Ausgleichs-Halten: Fiel die Prüfung des Fensters in einen Ausfall, galt es als verfehlt. Und die Suche nach dem Ziel wartete nur
    10 Minuten, dann galt das feste Ziel.
  - Lade-Bremse und Kalibrierhilfe: Sie warteten nur 10 Minuten. Bei der Vorgabe von byd_hvs reicht das nicht ganz, und sie lösten sich
    nach einer einzigen fehlgeschlagenen Abfrage.
- **Laden & Halten, Ladestand beim Start oder am Ladeende nicht lesbar:** Es setzte dann das Ziel als Notstromreserve, auch wenn der Akku
  tiefer stand, und der Wechselrichter lud aus dem Netz nach. Jetzt wartet es bis zu 3 Minuten. Bleibt der Ladestand weg, startet es nicht
  und meldet das. Endet gerade das Laden oder hebst du das Ziel an, bleibt die Reserve, wie sie ist. Zeigt dein Ladestand-Sensor dauerhaft
  nichts an, startet Laden & Halten nur noch, wenn es über die Entladesperre und ohne Netzladen hält.
  Wird Home Assistant neu gestartet, während der Start wartet, meldet es „Der Start wurde unterbrochen“ und schaltet sich aus.
- **Entlade-Bremse, angehobene Notstromreserve blieb stehen:** Nach dem Lösen soll wieder die Reserve von vorher gelten. Manchmal vergaß die
  Bremse diesen Wert zu früh, und die höhere Reserve blieb, bis sie jemand von Hand zurückstellte. Das passierte, wenn
  - du Laden & Halten beim Laden ausgeschaltet oder nur kurz ein- und wieder ausgeschaltet hast, während die Bremse eingriff oder gerade löste,
  - sie wenige Sekunden vor einer vollen Zehnerminute eingriff,
  - die Reserve erst nach mehr als einer Minute am Wechselrichter ankam oder der Web-Zugang länger weg war.

  Jetzt merkt sie sich den Wert, bis die Reserve 5 Minuten lang richtig steht und Laden & Halten nichts mehr zurückzustellen hat. So lange,
  meist 5 bis 15 Minuten nach dem Lösen, macht auch „Reserve nachführen“ noch Pause. „Gelöst“ steht nicht mehr doppelt im Logbuch.
- **Laden & Halten, Reserve nachholen:** Kam eine Änderung des Ziels nicht am Wechselrichter an, weil der Web-Zugang gerade weg war, blieb
  die Notstromreserve bis zum Ende auf dem alten Wert. Jetzt versucht es die Automation alle 15 Minuten noch einmal. Angehoben wird nur mit
  Netzladen und nur, wenn der Akku höchstens 5 Punkte unter dem Ziel oder mindestens 10 über der Reserve steht. Sonst sagt die Meldung,
  dass du das Ziel noch einmal ändern musst.
  Zwei Folgen: Stellst du die Reserve im Halten selbst über das Ziel, geht sie nach höchstens 15 Minuten zurück. Und lädt die Sonne nach
  einem vorzeitig beendeten Netzladen weiter, zieht das Halten bis zum Ziel mit.
- **Laden & Halten, Ladestand nicht lesbar:** Ging das erste Anheben verloren und war der Ladestand beim nächsten Versuch gerade nicht lesbar,
  wurde das Ziel selbst als Reserve gesetzt, und der Akku lud aus dem Netz, auch ohne Netzladen. Jetzt wartet die Automation.
- **Laden & Halten, verpasstes Ende:** War die Automation zur Endzeit gerade ausgeschaltet oder wurden die Automationen in dieser Minute neu
  geladen, lief das Halten weiter, bis es jemand ausschaltete. Jetzt endet es mit der nächsten Prüfung nach höchstens 16 Minuten („Zeit
  abgelaufen, nachgeholt“). Einen Neustart von Home Assistant hat es schon vorher richtig behandelt. Kommt der Befehl zum Sperren des
  Entladens erst wenige Sekunden nach dem Ende an, wird die Sperre wieder gelöst.
- **Laden & Halten, „Entladen sperren, 100 % halten“:** Wer das Halten ausschaltete und gleich damit neu startete, während der Akku noch
  aus dem Netz lud oder die Notstromreserve gerade zurückgestellt wurde, bekam stattdessen das Halten über die Reserve (höchstens 95 %).
  Jetzt gilt, was gewählt wurde.
- **Ladesperre beim Halten:** Startete Home Assistant genau beim Sperren neu oder kam der Befehl erst nach dem Ende an, konnte die Sperre
  stehen bleiben, und der Akku lud nicht mehr. Jetzt löst sie sich auch dann, selbst wenn der Befehl in den Sekunden zwischen dem Ende
  und dem Aufräumen ankommt. Startest du gleich nach dem Ende neu, bleiben dein neues Ziel und die Ladesperre stehen, auch wenn der Wechselrichter gerade langsam antwortet. Eine Sperre, die schon vor dem Halten von Hand
  gewählt war, wird dabei ebenfalls übernommen und am Ende gelöst. Ist der Steuermodus am Ende nicht lesbar, gilt sie nicht mehr als
  gelöst, sondern es geht weiter, sobald er wieder da ist. Fehlt der Helfer „Akku Ladesperre Eingriff“, sperrt sie nicht mehr und sagt das einmal.
  Ohne ihn blieb die Sperre am Ende stehen, ohne Meldung.
- **Zeitplan und Winter-Schonung** warten mit dem Start, solange Laden & Halten eine Entladesperre noch nicht lösen konnte. Bisher lehnte
  Laden & Halten den Start ab, und das Zeitfenster fiel aus.
- **Vollladen, Vorankündigung:** Sie kommt jetzt auch, wenn gerade Laden & Halten oder „Laden aus Netz“ läuft, mit dem Zusatz, dass es bis
  dahin beendet sein muss. Bisher fiel sie dann ohne Hinweis aus. Lädt der Akku gerade auf 100 %, kommt keine.
- **Vollladen, Meldung am Ende:** Ist der Ladestand am Ende nicht lesbar, wartet die Meldung. Kommt er nicht wieder, sagt sie nach 30 bis 40 Minuten,
  dass nicht bekannt ist, ob der Akku voll wurde, statt „Beendet ohne 100 %“.
- **Absturz von Home Assistant:** Home Assistant merkt sich Helfer nur alle 15 Minuten und beim normalen Beenden. Stürzte es kurz nach
  einem Eingriff ab, wusste die Automation danach nichts mehr davon: Die angehobene Notstromreserve, die Ladegrenze oder die Sperre blieb
  stehen, oder etwas schon Beendetes begann wieder. Jetzt wird der Stand zu Beginn und, wo nötig, am Ende eines Eingriffs gleich gesichert,
  auch von der Karte bei „Alles zurücksetzen“, „Kapazität messen“, Handbetrieb und „Nächste Ladung aussetzen“. Geprüft mit einem hart beendeten
  Test-Home-Assistant. Fällt genau in dieser Sekunde der Strom aus, kann der Stand trotzdem fehlen.
- **Laden & Halten, Zeit während eines Neustarts abgelaufen:** War der Wechselrichter kurz nach dem Start noch nicht erreichbar, ging das
  Zurückstellen der Notstromreserve verloren. Es kam eine Warnung, und die Reserve blieb bis zu 15 Minuten länger oben. Jetzt wartet die
  Automation bis zu einer Minute auf ihn.
- **Kalibrierhilfe:** Scheiterte beim Beginn das Schreiben der Entladeleistung, blieb die Entladebegrenzung am Wechselrichter stehen, und
  niemand löste sie. Jetzt schreibt die Kalibrierhilfe die Leistung in den nächsten 10 Minuten noch einmal und löst am Ende in jedem Fall.
  War das Entladen dann noch immer nicht begrenzt, zählt der Durchgang nicht als vollständig.
- **Lastspitzen, Netzladen begrenzen:** War der Steuermodus beim Laden kurz nicht lesbar, etwa nach einem Neustart, vergaß die Automation,
  dass sie die Ladeleistung gesenkt hatte. Der Akku lud dann bis zum Ende so langsam weiter. Jetzt hebt sie sie wieder an.
- **Karten, „Zurück“ im Browser:** Ein offenes Fenster, etwa „Paket“ oder die Einzelheiten eines Moduls, blieb unsichtbar offen, wenn man mit
  „Zurück“ den Reiter wechselte. Danach reagierte die Seite auf keinen Klick mehr. Jetzt schließt es sich. Läuft darin gerade etwas, zum
  Beispiel „Blueprints aktualisieren“, erst danach.
- **Zwei verschiedene Ladestand-Sensoren:** Der Hinweis beim Ausgleichs-Halten kommt jetzt auch ohne „Ziel selbst suchen“, schon 1 Punkt
  Unterschied kann dort zu viel sein. Neu ist ein leiser Hinweis bei Laden & Halten, wenn sein Sensor und der der Akku-Steuerung gerade
  3 Punkte oder mehr auseinanderliegen.
- **Mit 2.0:** Führt die Integration 2.0 eine Funktion aus, zeigen die Feineinstellungen nicht mehr die Werte der ausgeschalteten
  1.x-Automation, sondern sagen, wo die Werte jetzt stehen.
- **Prüfstand und Rückblick mit 2.0:** Sagt 2.0 zu einer Zeile im Logbuch, ob sie eine Warnung, ein Eingriff oder ein „hätte“ ist, richtet
  sich die Karte danach und nicht mehr nach dem deutschen oder englischen Wortlaut. Das braucht eine kommende Version von 2.0. Bis dahin und
  bei den Automationen des Pakets bleibt alles, wie es war.
- **Andere Sprachen** (dazu Akku-Bilanz 0.6.4, PV-Statistik 0.8.2, MPPT-Heatmap 0.8.6, Sonnen-Vorschau 0.4.4, PV-Auswertung 0.13.4): Steht Home Assistant auf einer Sprache, die es im Paket nicht gibt, etwa Schwedisch, sind jetzt alle Karten englisch.
  Bisher waren sieben davon deutsch. Willst du weiter Deutsch, trag in der Karte `language: de` ein.
- **„Helfer anlegen“ in allen zwölf Sprachen:** Neue Helfer bekommen ihren Namen in der Sprache der Karte, bisher waren sie außer auf Deutsch
  immer englisch. Schon angelegte behalten ihren Namen, die Entitäts-IDs sind überall gleich.
- **Neu, experimentell: Spitzen kappen ohne Web-Zugang** (eigener Blueprint `fronius_akku_spitzen_modbus.yaml`, Schalter unter „Lastspitzen“,
  Vorgabe aus). Unter einem Vorrat (Standard 20 %) sperrt sie das Entladen und gibt es nur für Spitzen über der Obergrenze frei, nur über
  Modbus. Lohnt sich nur mit einem Leistungspreis und bringt auch dann null bis wenige Euro im Jahr. **An keinem Wechselrichter getestet.**
  Nicht mit Notstrom verwenden. Fällt Home Assistant aus, bleibt der Akku gesperrt, bis du ihn freigibst. Beim Einschalten geht die Stufe
  auf „Beobachten“, und die Karte bietet den einen Helfer dafür an. In 2.0 gibt es das nicht.
- **„Alles zurücksetzen“, Stufe blieb „Aktiv“:** Nahm Home Assistant das Ausschalten einer Funktion nicht an, etwa weil die Verbindung kurz
  weg war, stand trotzdem „Zurückgesetzt“ da, und die Funktion griff später wieder ein. Jetzt versucht es die Karte noch einmal. Klappt
  auch das nicht, steht „nicht alles zurückgesetzt“ mit dem Namen der Stufe da. Stellst du eine Stufe währenddessen selbst wieder auf
  „Aktiv“, bleibt sie so.
- **„Alles zurücksetzen“, Seite im Schlaf:** Schlief die Seite dabei ein, etwa am gesperrten Handy, machte sie beim Aufwachen weiter, auch
  Stunden später, und konnte etwas beenden, das du inzwischen gestartet hattest. Jetzt verfällt der Vorgang nach 10 Minuten.
- **„Alles zurücksetzen“, Sperre blieb stehen:** Reagierte der Wechselrichter nicht oder war sein Steuermodus gerade nicht lesbar, vergaß die
  Karte trotzdem, dass Laden & Halten oder die Kalibrierhilfe gesperrt hatte. Die Sperre blieb, und keine Automation löste sie mehr. Jetzt
  bleibt das gemerkt, bis der Steuermodus nicht mehr auf der Sperre steht. Gelingt es der Karte nicht, steht „nicht alles zurückgesetzt“
  da, und die Automation versucht es weiter. Startest du Laden & Halten währenddessen neu, hebt die Karte dessen Sperre nicht mehr auf. Und
  startet Home Assistant dabei neu, wartet sie, statt „Zurückgesetzt“ zu melden.
- **Prüfstand, Urteil bei „Aktiv“:** Dort stand „kein Eingriff nötig“, auch wenn die Funktion beim Beobachten eingegriffen hätte oder gar
  nicht schaltet, etwa weil 2.0 sie nur beobachtet oder die Automation fehlt. Jetzt steht „schaltet nicht“ da, oder an wie vielen Tagen
  sie eingegriffen hätte. Läuft bei Lastspitzen nur eine der beiden Aufgaben, steht dort „teilweise“.
- **Karte mit ausgeblendeten Funktionen:** Mit `hold: false` und eingeblendetem Zeitplan stürzte die Karte ab. Und tippte man im
  Akku-Reiter auf eine Funktion, die auf der Seite „Steuerung“ ausgeblendet ist, öffnete sich „Laden aus Netz“. Beides ist behoben.
- **Lastspitzen, Einspeisen und Lade-Grenze:** Änderte man zwei Werte schnell nacheinander, ging der erste verloren. Jetzt bleiben beide.
- **Lade-Grenze, Logbuch:** Zwei Texte nannten Laden & Halten als Grund für ein gesperrtes Entladen, auch wenn etwas anderes gesperrt hatte.
- **Kleinigkeiten:** Vor „Blueprints aktualisieren“ zählt auch eine laufende Lade-Grenze als „läuft gerade“. Drei spanische Statuszeilen werden in
  der Übersicht richtig gekürzt.
- **Begleit-Integration 1.6.0 und Archiv-Skript 1.8.1** (die Integration ist ein eigenes Update):
  - Steht der Leistungssensor des Akkus in Home Assistant auf kW oder MW, rechnen Tagesarchiv und Tageslogs das jetzt um. Bisher nahmen
    sie die Zahl als Watt. Schon geschriebene Tage ändern sich nicht.
  - Neu unter „Konfigurieren“: **Modul getauscht am**. Danach zählen „Schwächstes Modul“, „Ausgleich aufgeholt“ und „Rückstand je Modul“
    nur, was nach diesem Tag kam. Einen Tausch gegen ein gleiches Modul kann die Integration nicht selbst erkennen.
  - Nach einem Wechsel auf Module mit anderer Zellzahl blieb „Rückstand je Modul“ leer. Behoben.
  - „Rückstand je Modul“ maß manchmal fast 0 Ah, obwohl ein Modul zurücklag. Das passierte, wenn eine Ladung erst bei rund 60 % begann.
    Solche Ladungen zählen nicht mehr, auch wenn nur ein Modul am Anfang schon darüber lag. Ein so entstandener Wert von früher bleibt
    gespeichert, die nächsten Messungen gleichen ihn aus. In den Dauerverlust gehen alte und neue Messungen getrennt ein.
- **Begleit-Integration 1.5.5** (schon veröffentlicht): In den Diagnosedaten stehen Rechner- und Benutzername einer Datenbank im Netz nicht mehr.

## Vollladen: Meldung auch nach einem Neustart (Akku-Steuerung 0.62.1, ein Blueprint) · Paket 1.78.1
Nach dem Update: Seite neu laden, dann **Blueprints aktualisieren** (Akku-Steuerung → „Blueprints aktualisieren“) für „Vollladen“.
Keine neuen Helfer, kein Neustart. Am besten nicht, während ein Vollladen läuft.

- **Vollladen:** Startet Home Assistant in den bis zu 3 Minuten neu, in denen die Meldung auf die 100 % des BMS wartet, oder werden die
  Automationen neu geladen, fiel die Meldung bisher aus. Jetzt kommt sie danach, sobald der Ladestand wieder lesbar ist. Ist nicht
  bekannt, ob das BMS inzwischen 100 % gemeldet hat, sagt sie das und nennt die Werte vom Ende des Ladens. Nach 12 Stunden entfällt sie.
- **„Alles zurücksetzen“** wartet nicht mehr auf ein Vollladen, das schon beendet und aufgeräumt ist und nur noch seine Meldung aufschiebt.
- **Anleitung berichtigt:** Ein falscher Ladestand weit unter dem Ziel zählt beim Ausgleichs-Halten erst, wenn er sich 15 Minuten lang nicht
  geändert hat. Springt er hin und her, zählt er auch danach nicht. Und lädt der Wechselrichter dabei nach, endet die Suche erst, wenn er
  die Reserve erreicht hat.
- **Begleit-Integration 1.5.4** (eigenes Update): Volle MAC-Adressen und die meisten ähnlich langen Kennungen in
  Entitäts-IDs, etwa bei Steckdosen und Zählern, werden in den Diagnosedaten ersetzt. Kurze können stehen bleiben. Der Ordner der
  Tageslogs verschwindet auch dann ganz, wenn er mit „/“ am Ende eingetragen ist.

## Auf Wunsch bei 100 % halten, Vollladen meldet richtig (Akku-Steuerung 0.62.0, drei Blueprints, Neo 3 0.5.6) · Paket 1.78.0
Nach dem Update: Seite neu laden, dann **Blueprints aktualisieren** (Akku-Steuerung → „Blueprints aktualisieren“) für „Laden & Halten“,
„Vollladen“ und „Ausgleichs-Halten“. Keine neuen Helfer, kein Neustart. Am besten nicht, während einer davon gerade läuft.

- **Laden & Halten über 95 %:** Die Notstromreserve eines GEN24 geht nur bis 95 %, bei Ziel 100 % hielt der Akku deshalb bei 95 %. Liegt das
  Ziel darüber, fragt die Karte jetzt beim Start: mit Reserve wie bisher, oder **für diesen einen Lauf** das Entladen sperren und beim Ziel
  halten. Der nächste Start hält wieder über die Reserve. Aus dem Netz nachgeladen wird bei gesperrtem Entladen nicht, ohne Sonne sinkt der
  Ladestand langsam.
  **Nicht getestet** ist, ob der Wechselrichter den Akku bei Stromausfall trotz Sperre freigibt; die Karte sagt das vor dem Start.
  Gefragt werden nur Administratoren.
- **Vollladen:** Es meldete manchmal „Beendet ohne 100 %“, obwohl der Akku voll war. Der Wechselrichter zeigt 100 % oft einige Sekunden vor
  dem BMS. Fehlen dem BMS am Ende höchstens 5 %, wartet die Meldung jetzt bis zu 3 Minuten.
- **Ausgleichs-Halten, „Ziel selbst suchen“:** War die Automation eine Weile aus und stand die Anzeige des
  Ladestands seither, konnte das Ziel über dem echten Stand liegen, und der Wechselrichter hätte aus dem Netz geladen. Jetzt wartet die Suche
  auf das nächste Fallen der Anzeige. Nach einem Neustart von Home Assistant hilft das nur bei Sprüngen über 4 %. Ein einzelner falscher
  Messwert wie 0 % verstellt das Ziel nicht mehr und beendet den Durchgang nicht.
- **Derselbe Ladestand-Sensor:** Ausgleichs-Halten, Laden & Halten und Akku-Steuerung müssen denselben benutzen. Mit den Vorgaben ist das so.
  Es steht jetzt an der Eingabe und in der Anleitung. Sucht das Ausgleichs-Halten sein Ziel selbst, warnt die Karte bei verschiedenen Sensoren
  in Ausgleichs-Halten und Laden & Halten.
- **Karte:** Nach „Blueprints aktualisieren“ stimmen der Hinweis „experimentell“ und offene Feineinstellungen sofort, nicht erst nach
  10 Minuten. Fehlt der Helfer für die Ladeleistung, steht „–“ statt „0 W (0,00 C)“. Die Statuszeile nennt die Suche auch nach dem ersten
  Durchgang.
- **PV-Auswertung Neo 3 (0.5.6):** Texte unter der Tageskurve stoßen am schmalen Handy nicht mehr zusammen, am iPad bleibt keine leere Fläche.
  „Zellen heute“ zeigt die Modulspannung mit zwei Nachkommastellen und den Ausgleich als Punkte oder Balken, wie unter „Alle Werte“ gewählt.
- **Begleit-Integration 1.5.3** (eigenes Update): Diagnosedaten enthalten die Seriennummer auch dann nicht mehr, wenn sie Teil einer
  Entitäts-ID ist.
- **Berichtigt zu „Ziel selbst suchen“:** Die Suche hält erst an, wenn der angezeigte Ladestand das nächste Mal fällt. Fragt byd_hvs nur alle
  10 Minuten ab, hält sie bei hoher Hauslast mehrere Prozent tiefer; die Anleitung nannte dafür zu kleine Höchstwerte.
- **Nachgetragen zu 1.76.0:** Ein in der Karte eingestelltes „Fenster“ geht der Eingabe in der Automation vor. Und wie das Fenster nach dem
  Senken bleibt auch das obere Ziel während des Ladens so, wie es beim Start war; bis 1.75 galt eine Änderung sofort.

## Ausgleichs-Halten: Ziel selbst suchen, experimentell (Akku-Steuerung 0.61.0, ein Blueprint) · Paket 1.77.0
Nach dem Update: Seite neu laden, dann **Blueprints aktualisieren** (Akku-Steuerung → „Blueprints aktualisieren“) für „Ausgleichs-Halten“.
Danach **Helfer anlegen**: Neu ist `input_text.akku_ausgleich_gelernt`. Kein Neustart. Am besten nicht, während ein Durchgang läuft. Wer den
Schalter nicht anrührt, merkt von der Änderung nichts.

- Neuer Schalter **„Ziel selbst suchen (experimentell)“** in den Feineinstellungen des Ausgleichs-Haltens, Vorgabe aus. Statt auf ein festes
  Ziel zu senken, vergleicht die Automation beim Entladen jede Minute die Module. Liegt eines 3 Minuten lang mindestens 15 mV unter den anderen
  seines Turms, hält sie dort an, zwischen 65 % und 5 % unter dem oberen Ziel. Findet sie nichts, endet der Durchgang.
- **Zuerst mit „Nur beobachten“ laufen lassen.** Entlädt der Akku von selbst durch diesen Bereich, steht im Logbuch, wo sie angehalten hätte.
- Sind die Zellwerte der Module 10 Minuten lang nicht lesbar, gilt ein festes Ziel: der mittlere der letzten drei gefundenen Werte, sonst das
  „Fenster“. Alle bisherigen Prüfungen und Abbrüche bleiben.
- **Nicht belegt:** Der Mehrertrag ist nur gerechnet, die Grenzen stammen von einer Anlage. Hinkt nur eine einzelne Zelle statt eines ganzen
  Moduls, findet die Suche nichts. An einer echten Anlage lief sie noch nicht.
- Braucht die Modul-Sensoren von byd_hvs mit den Zellspannungen und mindestens zwei Module je Turm. Am besten fragt byd_hvs alle 30–60 s ab.
  Ein einzelner Messwert reicht nie, auch nicht bei seltener Abfrage. Lädt der Akku zwischendurch, wartet die Suche, bis er wieder so tief ist
  wie davor. Bleibt die Anzeige des Ladestands stehen, hält sie nicht an, sonst könnte der Wechselrichter aus dem Netz laden.

## Ausgleichs-Halten in ganzen Prozent (Akku-Steuerung 0.60.0, zwei Blueprints) · Paket 1.76.0
Nach dem Update: Seite neu laden, dann **Blueprints aktualisieren** (Akku-Steuerung → „Blueprints aktualisieren“) für „Ausgleichs-Halten“ und
„Winter-Schonung“. Danach **Helfer anlegen**: Neu ist `input_text.akku_ausgleich_werte`. Ohne ihn läuft alles, nur das Fenster lässt sich
nicht in der Karte ändern. Kein Neustart. Am besten nicht, während ein Durchgang des Ausgleichs-Haltens läuft.

- **Ausgleichs-Halten:** Das Ziel zum Halten („Fenster“) steht jetzt in den Feineinstellungen der Karte, in ganzen Prozent. Bisher
  stand es nur in der Automation, und sie rundete auf 5 %. Es liegt weiterhin mindestens 5 % unter dem oberen Ziel. Die Vorgabe bleibt
  70 %. Im Zweifel etwas höher wählen: Liegt es zu tief, gleicht das BMS gar nicht mehr aus.
- Ist das Ziel schon gesenkt, gilt für diesen Durchgang der alte Wert. Eine Änderung zählt erst beim nächsten.
- Der Logbuch-Eintrag „Spreizung unter 20 mV …“ kündigt kein Nachführen des Ziels nach unten mehr an.
- **Regler „Ziel-Ladestand“** in ganzen Prozent, auch im Zeitplan. Das gilt auch, wenn der Helfer noch mit Schritt 5 angelegt ist;
  umstellen muss man ihn nicht. Im Fahrplan zieht man das Ziel weiter in 5-%-Schritten, ein krummer Wert bleibt
  beim Öffnen und beim Starten stehen.
- **Winter-Schonung:** „Laden auf“ ebenfalls in ganzen Prozent, die Vorgabe bleibt 10 %. Bis der Blueprint aktualisiert ist, rundet die alte
  Automation weiter auf 5 %.

## C-Werte bei allen Akku-Leistungen (Akku-Steuerung 0.59.2) · Paket 1.75.1
Nach dem Update die Seite neu laden. Keine neuen Blueprints, keine Helfer, kein Neustart.

- Die C-Rate („2,5 kW (0,20 C)“) stand bisher nur bei einem Teil der Leistungen. Jetzt steht sie bei jeder Lade- und Entladeleistung des
  Akkus: in den Feineinstellungen von „Vollladen“ und „Sanftes Netzladen“, bei der „Lade-Grenze“, in den Statuszeilen, oben unter „Was gerade
  läuft“, in der Liste, bei „Kapazität messen“ und auf den Leistungstasten im Fahrplan.
- Gilt eine Leistung je Turm, gilt auch die C-Rate für einen Turm.
- „Lastspitzen“, „Einspeisen“ und „Eigenverbrauch“ bleiben ohne C-Rate: Diese Werte gelten am Netzanschluss, nicht am Akku.
- Wie bisher blendet `c_rate: false` alle C-Werte aus. Ohne bekannte Akku-Größe stehen keine da.

## Daten-Import und Neo 3 in allen zwölf Sprachen (Daten-Import 0.4.0, Neo 3 0.5.0, Akku-Zellen 0.54.4, Akku-Steuerung 0.59.1, Akku-Bilanz 0.6.3, PV-Auswertung 0.13.3, PV-Statistik 0.8.1, MPPT-Heatmap 0.8.5, Sonnen-Vorschau 0.4.3, Dashboard „BYD Akku“ 0.4.5, vierzehn Blueprints, Begleit-Integration 1.5.2) · Paket 1.75.0
Nach dem Update: Seite neu laden, dann **Blueprints aktualisieren** (Akku-Steuerung → „Blueprints aktualisieren“). In der Funktion ändert
sich nur der „Wochenbericht“. Bei den anderen dreizehn sind es nur Texte, fast alle auf Englisch: „Akku-Steuerung“, „Ausgleichs-Halten“,
„Entlade-Bremse“, „Kalibrierhilfe“, „Laden & Halten“, „Lade-Grenze“, „Ladesperre“, „Reserve nachführen“, „Sanftes Netzladen“, „Vollladen“,
„Winter-Schonung“, „Zeitplan“ und „Zellwarnung“. Auf Deutsch ändern sich davon nur die Beschreibung der „Zellwarnung“ und die Startmeldung von
„Vollladen“, die übrigen bekommen nur den neuen Stand. Keine Helfer, kein Neustart. Begleit-Integration 1.5.2 ändert nur Texte (Update mit Neustart, wann es passt).

- Die Karte „Daten-Import“ gibt es jetzt auch auf Italienisch, Französisch, Spanisch, Portugiesisch, Tschechisch, Polnisch,
  Slowenisch, Kroatisch, Slowakisch und Niederländisch. Bisher erschien sie dort auf Englisch. Sie nimmt die Sprache von Home
  Assistant; festlegen lässt sie sich mit `language:`. In jeder anderen Sprache bleibt es bei Englisch.
- Am Handy ragte die Spaltenauswahl bei langen Spaltennamen rechts aus der Karte, vor allem auf Englisch. Behoben.
- Lesen, Vergleichen, Schreiben und Zurücknehmen sind gleich geblieben. Die Spalten eines Solar.web-Exports erkennt die Karte
  weiterhin nur auf Deutsch sicher, in anderen Sprachen wählt man sie von Hand.
- **Neo 3** spricht jetzt dieselben zwölf Sprachen, mit Zahlen, Datum und Himmelsrichtungen wie dort üblich. Bisher waren die beiden Reiter
  „Akku“ und „Steuerung“ außer auf Deutsch immer Englisch. In jeder anderen Sprache bleibt es bei Englisch. Auf Deutsch steht unter der
  Tageskurve jetzt „Höchstwert 90 %“ statt „höchstens 90 %“, sonst ist alles gleich.
- Die Übersetzungen von Daten-Import und Neo 3 sind maschinell erstellt und nicht von Muttersprachlern geprüft. Wer einen Fehler findet,
  meldet ihn bitte.
- **Kostal und SMA unter 2.0:** Nimmt 2.0 „Laden aus Netz“ oder „Entladen“ mit diesem Wechselrichter gerade nicht an, sagt die Karte
  „Akku-Steuerung“ das jetzt und zeigt den Grund aus 2.0. Bisher sprang der Modus ohne Erklärung auf „Automatik“ zurück. Dazu ist der Satz für
  Funktionen neu gefasst, die 2.0 mit Kostal oder SMA vorerst nur beobachtet. Beides erscheint erst mit einer Fassung von 2.0, die diese
  Wechselrichter steuern kann; 2.0.0b19 kann das noch nicht. Mit Fronius und ohne 2.0 ändert sich nichts. Geprüft mit einem nachgebauten SMA,
  nicht mit echten Geräten und nicht mit einem Kostal.
- **Wochenbericht:** Schaltete man „Lastspitzen“ aus, während es gerade das Netzladen begrenzte, galt auch das Ende der Begrenzung als Eingriff.
  Lag es an einem anderen Tag als der Beginn, stand im Bericht ein Tag zu viel. Betraf nur den Bericht und nur deutsche Meldungen.
- **Option in byd_hvs heißt jetzt überall wie auf dem Schirm:** „Zelldaten pro Modul aggregieren“ statt „Module zusammenfassen“, auf Englisch
  “Aggregate cell data per module”, dazu “Scan Interval”. Betrifft die Karte „Akku-Zellen“ (alle Sprachen), die Anleitungen, den Blueprint
  „Zellwarnung“ und die Begleit-Integration. byd_hvs selbst gibt es nur auf Deutsch und Englisch, deshalb steht in den anderen Sprachen der
  englische Name.
- **Englische Texte:** Neun Meldungen von „Ausgleichs-Halten“, „Laden & Halten“, „Vollladen“ und „Reserve nachführen“ und fünf Texte der Karte
  „Akku-Steuerung“ nennen Stufen, Regler und Felder jetzt so, wie die Karte sie zeigt, zum Beispiel “Observe”. Die Steuerung ist unverändert.
- **Englische Meldungen zeigen Modus und Stufe auf Englisch:** Bisher stand dort der deutsche Wert des Helfers, zum Beispiel “Laden aus Netz” ended.
  Jetzt steht “Charge from grid” ended, mit denselben Wörtern wie in der Karte. Betrifft elf Blueprints. Die Helfer selbst behalten ihre deutschen
  Werte, denn darauf prüfen Automationen und Karte. Meldungen, die schon im Logbuch stehen, bleiben, wie sie sind. Dazu
  sind drei Beschriftungen im englischen Blueprint „Ausgleichs-Halten“ übersetzt, die noch deutsch waren.
- **Menüs heißen in den Karten jetzt wie in Home Assistant:** In zehn Sprachen standen Wege wie „Einstellungen → Automationen & Szenen →
  Blueprints“ mit Namen da, die es in Home Assistant so nicht gibt. Jetzt sind es die Namen aus Home Assistant 2026.12, geprüft in allen zwölf
  Sprachen. In älteren Fassungen heißen einzelne Menüs etwas anders, zum Beispiel auf Spanisch „Ajustes“ statt „Configuración“.
- **Ein Wort je Sache:** Für den Reiter „Steuerung“, den Steuermodus, „Laden & Halten“, den Durchgang der Kalibrierhilfe, den Akku, den
  Wechselrichter, die Automation und das BMS-Log gab es in einigen Sprachen zwei Wörter, dazu wechselte die Anrede zwischen Du und Sie. Das ist
  jetzt einheitlich. Betrifft nicht Deutsch und Englisch. Muttersprachler haben auch diese Texte nicht geprüft.
- **Klarer gesagt:** Nach „Alles zurücksetzen“ steht jetzt „zusätzlich gestellt“ statt „nachgeholfen“, auch im Logbuch. Die Meldung beim Start von
  „Vollladen“ sagt „Nur noch 500 W, sobald die Spannung der höchsten Zelle hoch steigt“ statt „Ab 500 W Endleistung …“. Beides in allen
  Sprachen, in denen es den Text gibt.
- **Anleitung:** neuer Abschnitt für alle, die noch die alte Integration „Fronius Modbus“ von redpomodoro haben. Bitte nicht löschen, auch
  wenn Home Assistant dazu auffordert, sondern [umsteigen](fronius-gen24/README.md#umstieg-von-redpomodoro). So bleiben fast alle Entitäten
  und ihr Verlauf erhalten.

## Neo 3, eine dritte Ansicht für Akku und Steuerung; Steuerung sicherer, wenn sich Läufe überschneiden (Neo 3 0.4.1, Akku-Steuerung 0.58.0, Akku-Zellen 0.54.1, PV-Auswertung 0.13.2, Dashboard „BYD Akku“ 0.4.4, zehn Blueprints) · Paket 1.74.0
Nach dem Update: Seite neu laden, dann **Blueprints aktualisieren** (Akku-Steuerung → „Blueprints aktualisieren“) – „Akku-Steuerung“,
„Laden & Halten“, „Lade-Bremse“, „Vollladen“, „Kalibrierhilfe“, „Entlade-Bremse“, „Lade-Grenze“, „Ladesperre“, „Lastspitzen“ und „Wochenbericht“ sind neu.
Keine Helfer, kein Neustart.

**Die Lade-Bremse verhält sich anders:** Sie bleibt länger im Eingriff als bisher (siehe unten).

**Neo 3** (neu, Vorgabe bleibt „Neu“)
- „Alles in einer Ansicht“ und das Dashboard „BYD Akku“ haben rechts oben eine dritte Wahl: **Neo 3 | Neu | Klassisch**, am Handy unter ⇆. Neo 3 zeigt
  die Reiter „Akku“ und „Steuerung“ mit dem Ergebnis zuerst, alle Werte sind einen Tipp tiefer. Die anderen Reiter bleiben gleich.
- **Akku:** dein Turm als Bild, gefüllt bis zum Ladestand, woher der Strom darin kommt, ob es dem Akku gut geht und ob ein Modul auffällt.
- **Steuerung:** was der Akku gerade tut, was als Nächstes ansteht und welche Automatik eingreift, nur beobachtet oder aus ist. Es sind dieselben
  Funktionen und Rückfragen wie bisher, nur „Jetzt beenden“ fragt noch einmal nach. Dafür braucht es den Reiter „Steuerung“.
- Nur auf Deutsch und Englisch, in anderen Sprachen sind diese beiden Reiter Englisch. Die Achse unter „Als Nächstes“ zählt immer bis 24 Stunden.
  Geprüft in Chrome am Computer, noch nicht gezielt auf echten Handys und in den Apps. [Anleitung](docs/anleitung.md#neo-3).

**Blueprint „Akku-Steuerung“**
- **Ende eines Modus:** Endete ein Netzladen von selbst und war der Meldedienst langsam, schrieb die Automation erst nach der Meldung noch
  einmal „auto“ und führte erst dann die Zusatz-Aktionen aus. Dauerte die Meldung rund 20 Sekunden, fiel das genau mit dem Moment zusammen, in
  dem Laden & Halten die Notstromreserve anhebt. Jetzt stellt ein Lauf den Wechselrichter, führt die Zusatz-Aktionen gleich danach aus und
  schickt die Meldung daneben.
- **Neuer Modus bleibt:** Wartete die 5-Minuten-Prüfung, das alte Ende oder das alte Ziel noch hinter einem langen Lauf und startete jemand
  inzwischen einen neuen Modus, wurde der gleich wieder beendet. Jetzt gelten nur noch Ziel und Endzeit des neuen Modus.
- **Prüfung stellt mehr richtig:** Steht der Wechselrichter bei laufendem „Laden aus Netz“ oder „Entladen“ auf dem entgegengesetzten Modus oder auf
  „Entladen sperren“, setzt die Prüfung ihn neu. Bisher tat sie das nur bei „auto“.
- **Ehrlichere Warnung:** Lässt sich der Steuermodus nicht stellen, steht „versucht es alle 5 Minuten wieder“ nur noch da, wenn das auch stimmt. Sonst sagt
  die Warnung, dass du nachsehen oder ihn selbst stellen musst – auch im Handbetrieb, denn da versucht es die Automation erst danach wieder.
- **Entladesperre bleibt:** War der Wechselrichter kurz nicht erreichbar, konnte die Wiederholung eine Entladesperre von Laden & Halten, die inzwischen
  stand, mit „auto“ aufheben.
- **Zusatz-Aktionen nach einer Korrektur** laufen jetzt auch, wenn der Meldedienst fehlt oder hängt. Sperrt oder begrenzt in den 3 Sekunden davor
  eine andere Automation, entfallen sie, denn sie höben das wieder auf.

**Blueprint „Laden & Halten“**
- **Halten endet, während die Entladesperre noch unterwegs ist:** Kam die Sperre erst nach dem Ende an und nahm der Wechselrichter danach eine Zeit
  lang keine Befehle an, konnte sie stehen bleiben, obwohl die Meldung „Entladesperre gelöst“ sagte. Jetzt wartet das Ende sie ab und löst sie,
  notfalls bei einem späteren Versuch. Lädt der Wechselrichter nach dem Ende weiter aus dem Netz, sagen das die Meldung und die Karte.
- **Weniger Fehlalarme am Ende:** Ist der Steuermodus beim Umstellen kurz nicht verfügbar, wartet das Ende bis zu 15 Sekunden, statt gleich
  „weiter gesperrt“ zu melden. Misslingt es wirklich, kommt eine Meldung, danach höchstens eine je halbe Stunde (nach einem
  Neustart gleich wieder eine).
- **„Laden aus Netz“ gewählt, während die Sperre noch versucht wird:** Die Versuche hören auf, statt das Laden wieder zu sperren.
- **Wieder eingeschaltet, während die Notstromreserve nachgeholt wird:** Das neue Halten läuft weiter. Bisher schaltete der alte Lauf es aus.
- **Reserve bleibt unten:** Ein Lauf, der noch wartete, konnte die Notstromreserve nach dem Ende (etwa bei Stromausfall) wieder anheben, und niemand
  stellte sie zurück. Jetzt sieht er vorher nach, ob Laden & Halten noch läuft. Nach einem Neustart steht „wieder gestellt“ nur noch in der Meldung,
  wenn die Reserve wirklich zurück ist.
- **„Jetzt beenden“ am Handy** (und jede andere Automation, die den Schalter ausschaltet): Hält Laden & Halten über die Notstromreserve, lud der Akku
  danach weiter bis zum Ziel, und die Reserve ging erst nach bis zu 15 Minuten zurück. Jetzt endet das Laden sofort, die Reserve folgt gleich
  danach. Wählt nach dem Ausschalten jemand „Laden aus Netz“ neu, läuft dieses Laden weiter.

**Blueprint „Lade-Bremse“**
- **Löst nicht mehr zu früh:** Bisher genügte ein kurzer Moment ohne Ladung (Wolke) oder ein Ladestand von 99,5 %. Die Bremse löste, obwohl die
  höchste Zelle noch über dem Freigabewert lag. Nach einer Wolke fing sie mit hoher Leistung neu an, bei vollem Akku griff sie gar nicht mehr ein.
  Jetzt löst sie in „Automatik“ erst unter dem Freigabewert oder wenn der Akku 10 Minuten nicht geladen hat. Bei vollem Akku senkt sie weiter,
  wenn die Zelle steigt.
- **Sensor kurz weg:** Ein Ausfall der höchsten Zellspannung oder ein unmöglicher Wert galt als 0 V und löste die Bremse. Jetzt überspringt sie
  das und löst erst, wenn der Wert 10 Minuten fehlt. Fällt die Akku-Leistung aus, zählt das nicht mehr als „lädt nicht“.
- **Von „Nur beobachten“ auf „Aktiv“:** Hatte sie beim Beobachten schon bis zur Mindestleistung heruntergezählt, griff sie danach oft lange nicht ein.
  Jetzt fängt sie bei der aktuellen Ladeleistung an. Bis dahin blockiert der alte Wert die Lade-Grenze nicht mehr.
- **Befehl kam nicht an:** Zeigt der Wechselrichter eine höhere Begrenzung als gewollt, schreibt die Bremse sie noch einmal. Bisher tat sie das nicht
  mehr, sobald sie bei der Mindestleistung war.
- Solange die Bremse eingreift, warten Entladesperre (Laden & Halten), Lade-Grenze und Kalibrierhilfe. Das dauert jetzt länger als bisher: nach
  einer Ladepause bis zu 10 Minuten, bei vollem Akku und Sonne auch Stunden. Entlädt der Akku, löst sie meist bald.

**Blueprint „Vollladen“**
- **Laden & Halten endet genau zur Prüfzeit** (etwa ein Zeitfenster bis 01:00): Es schrieb noch die Notstromreserve zurück, und das Vollladen fiel für
  diesen Tag aus. Jetzt wartet es bis zu 5 Minuten auf das Ende und startet dann. „Demnächst“ in der Karte rechnet das vorher schon mit.

**Blueprint „Kalibrierhilfe“**
- Unmögliche Zellspannungen (außerhalb von 2,5 bis 4,0 V) starten sie nicht mehr, lösen sie nicht und zählen nicht als fertiger Durchgang.
- Fiel nach zwei Stunden nur die Akku-Leistung kurz aus, galt das als „Akku entlädt nicht mehr“ und damit als fertiger Durchgang. Jetzt nicht mehr.

**Leistungssensor in kW oder MW** (acht Blueprints und drei Karten)
- **Wen es betrifft:** nur wer beim Sensor für die Akku-Leistung (bei „Lastspitzen“: Netzleistung, beim „Wochenbericht“: PV-Leistung) in Home
  Assistant die Einheit auf kW umgestellt oder einen anderen Sensor in kW eingetragen hat. byd_hvs liefert W, da ändert sich nichts.
- **Blueprints:** Sie lasen die Zahl immer als Watt, aus 1,8 kW wurden 1,8 W. Lade-Bremse, Entlade-Bremse, Lade-Grenze, Kalibrierhilfe und „Lastspitzen“
  griffen dadurch nie ein, **der Schutz durch die Bremsen fehlte also ganz**, und die Warnungen „lädt trotz Sperre“ und „entlädt trotz Entladesperre“ blieben aus.
  Der Wochenbericht zählte Laden mit Sonne als Netzladen, wenn dort ein PV-Sensor in kW eingetragen ist. Jetzt rechnen sie kW und MW um.
- **Karten:** Akku-Zellen zeigte „Ruhe“, obwohl der Akku lud oder entlud, auch beim Abspielen eines Tages und bei „Modul nachrüsten“. Die
  Akku-Steuerung zeigte dasselbe, wenn ihre Sensoren für Lade- und Entladeleistung kW liefern, und der Reiter „Akku“ in „Alles in einer Ansicht“
  „ruht“, auch beim Entlangfahren am Verlauf. Alle drei rechnen jetzt um.
- **Noch offen:** Stand `sensor.byd_power` selbst auf kW, hat das Tagesarchiv die Leistung tausendmal zu klein gespeichert, ohne eingetragene
  Akku-Zähler auch geladen und entladen, und die kWh je 100 % fehlen. Stellst du den Sensor auf W, stimmen neue Tage; schon gespeicherte bleiben falsch.

**Karten**
- **Uhrzeiten wie im Profil:** Akku-Steuerung und Akku-Zellen zeigen Uhrzeiten jetzt im Uhrzeitformat deines Profils (12 oder 24 Stunden), auch an den
  Achsen. Auf Englisch stand unter „Demnächst“ „charges at 01:00“ neben „02:00 AM“, und die Einstellung im Profil galt gar nicht. Zum Eintippen bleiben es 24 Stunden,
  ebenso in Texten, die fertig aus dem BMS-Log und den Blueprints kommen.
- **Akku-Steuerung mit 2.0:** „Blueprints älter als das Paket“ nennt nur noch Vorlagen, die eine eingeschaltete Automation benutzt. Was 2.0 schon
  übernommen hat, braucht keine neue Fassung. Weggeklickt bleibt der Hinweis weg, bis eine neue Fassung dazukommt.
- **Vollladen:** Wer kurz nach dem Öffnen der Seite erst „Tagsüber“ und dann wieder „Nachts“ tippte, bekam 01:00 statt der Prüfzeit aus der
  Automation (mit 2.0: aus dessen Dialog). Jetzt gilt wieder diese.
- **Statuszeile des Zeitplans:** Ist das Ziel schon erreicht und hält das Zeitfenster nur, steht dort „hält“ statt „lädt bis …“, wie bei „Demnächst“.
- **„Demnächst“ ohne Verbrauchsprofil** sagt jetzt auch dann, dass der Zeitplan aussetzt, wenn ein Vollladen schon vor dem Zeitfenster beginnt
  und lange lädt.
- **Dashboard „BYD Akku“:** Beim Feld „Beim Öffnen“ steht jetzt, dass sich danach jedes Gerät den zuletzt angetippten Reiter merkt.
- **Akku-Zellen:** Die Info sagt genauer, was ohne Begleit-Integration fehlt: Den Knopf „Verlauf & Bericht“ gibt es, er zeigt dann nur „Zyklen“.
- **Akku-Zellen „⏱ Abfrage“:** Der Hinweis sagt jetzt, dass die Werte nicht schneller als etwa alle 20 s kommen, auch wenn 10 oder 15 s eingestellt sind.

**Anleitung**
- Neu: [Nach dem Einbau](docs/anleitung.md#nach-dem-einbau) – woran man erkennt, dass neue Module weniger Ladung hatten als die alten, was hilft und
  wann der Fachbetrieb gefragt ist. Das Fenster „Modul nachrüsten“ verweist darauf.

**Geprüft:** Blueprints an Wegwerf-Home-Assistants 2026.12 und 2024.11 mit nachgebautem Wechselrichter (hängt, nimmt nichts an, ist kurz nicht
verfügbar) und einem Meldedienst, der hängt oder fehlt, dazu mit 1920 zufälligen Abläufen in einer Simulation; die Karten mit ihren echten
Funktionen und im Browser mit echtem 2.0. Gegenversuche mit 1.73.2 zeigen die Fehler. Nicht an einer echten Anlage geprüft.

## Wechselrichter zuerst, Meldung danach (Akku-Steuerung 0.57.2, zwei Blueprints) · Paket 1.73.2
Nach dem Update: Seite neu laden, dann **Blueprints aktualisieren** (Akku-Steuerung → „Blueprints aktualisieren“) – „Akku-Steuerung“ und
„Laden & Halten“ sind neu. Keine Helfer, kein Neustart.

- **Netzladen oder Entladen endet sofort (Blueprint Akku-Steuerung):** Bei erreichtem Ziel oder abgelaufener Höchstdauer schickte die
  Automation erst die Meldung und stellte dann den Wechselrichter auf „auto“. Antwortete der Meldedienst nicht (Handy nicht erreichbar: rund
  10 Sekunden je Gerät), lud oder entlud der Akku so lange weiter. Jetzt kommt erst der Wechselrichter, dann die Meldung. Verstellt nach dem
  Netzladen eine andere Automation den Steuermodus (Ladesperre, Lade-Grenze), während die Meldung noch läuft, bleibt ihr Wert stehen.
- **Verbindungsabbrüche verstopfen die Akku-Steuerung nicht mehr:** Fiel die Verbindung zum Wechselrichter mehrmals kurz aus, während ein Lauf
  noch wartete, war die Warteschlange der Automation voll („Maximum number of runs exceeded“ im Protokoll), und weitere Auslöser gingen
  verloren. Solche Wechsel starten sie jetzt gar nicht mehr. Die Sperre für nicht erlaubte Benutzer wirkt wie bisher.
- **Laden & Halten schaltet sich aus, auch wenn die Meldung scheitert (Blueprint):** Gab es den eingetragenen Meldedienst nicht mehr, etwa nach
  einem Handywechsel, brach die Automation am Ende ab. Der Schalter blieb an, und der Zeitplan startete danach kein Zeitfenster mehr.
  **Steht bei Laden & Halten noch der Knopf „Beenden“, obwohl die Zeit vorbei ist: einmal drücken**, am besten vor „Blueprints aktualisieren“, und
  in der Automation den neuen Meldedienst eintragen.
- **Vollladen „Nachts“ (Fehler aus 1.73.1):** Ein Tipp auf das schon gedrückte „Nachts“ stellte 01:00 ein, wenn die Karte die Prüfzeit noch nicht
  kannte – kurz nach dem
  Öffnen der Seite, nach einer Unterbrechung oder (mit `admin_only: false`) ohne Admin-Rechte. Stand in der Automation oder in 2.0 eine andere Zeit, galt sie dann
  nicht mehr. **Prüfe kurz die Uhrzeit beim Vollladen, wenn du 1.73.1 benutzt hast.** Steht dort 01:00 und du hattest eine andere Zeit, trag
  sie im Feld daneben wieder ein. Ein Tipp auf das schon gedrückte „Nachts“ ändert jetzt nichts, solange die Karte darauf noch keine Antwort hat.
- **Statuszeile des Zeitplans:** Sie sagte „startet morgen um 02:00“, während „Demnächst“ dasselbe Zeitfenster aussetzte. Jetzt steht in beiden
  dasselbe, etwa „setzt morgen um 02:00 voraussichtlich aus: Vollladen ist fällig“.
- **Ohne Verbrauchsprofil** (keine Solarprognose oder kein Netzbezug in den Energie-Einstellungen) nannte „Demnächst“ nie, dass der Zeitplan
  aussetzt. Jetzt nennt es die Gründe, die es auch ohne Prognose kennt: Akku-Modus, Laden & Halten, fälliges Vollladen (das entfällt, wenn die
  Sonne den Akku vorher voll macht). Läuft gerade ein Netzladen von Hand und kennt die Karte die Akkugröße nicht, sagt sie kein Aussetzen voraus.
- **Zeitplan, wenn 2.0 die Akku-Steuerung und Laden & Halten nur beobachtet:** Hält der Zeitplan nur, weil das Ziel schon erreicht ist, sah alles in
  Ordnung aus. Jetzt steht wieder dabei, dass der Wechselrichter keinen Befehl bekommt (Rückschritt aus 1.73.1).
- **Wechselrichter lädt ungesteuert weiter (mit 2.0):** Die Kurve im Fahrplan steigt jetzt bis 100 % und bleibt dort (wenn die Karte die
  Akkugröße kennt). In 1.73.1 stimmte das nur,
  wenn „Halten bis“ spät genug lag; danach fiel sie, und „Demnächst“ sagte, der Akku erreiche die Reserve.
- **„Alles zurücksetzen“ bei mehreren Wechselrichtern:** Die Karte sagte „Es läuft nichts – der Wechselrichter steht schon auf Automatik“, ohne es zu
  wissen. Jetzt sagt sie, dass sie es hier nicht weiß, auch im Logbuch. Greift Lade-Bremse, Lade-Grenze oder Kalibrierhilfe gerade ein, steht der
  Satz auch nicht mehr da: Dann ist der Wechselrichter nicht auf Automatik.
- **Französisch:** Der Text, wenn „Zurücksetzen“ nicht geht, sagte, es gebe keinen Speicher-Steuermodus. Gemeint war: keinen oder mehrere.
- **Geprüft:** Blueprints an Wegwerf-Home-Assistants 2026.12 und 2024.11 mit nachgebautem Wechselrichter und einem Meldedienst, der hängt oder
  fehlt; die Karte mit ihren echten Funktionen und im Browser mit echtem 2.0. Gegenversuche mit 1.73.1 zeigen die Fehler. Nicht an einer
  echten Anlage geprüft.

## „Zurücksetzen“ bei mehreren Wechselrichtern, Fahrplan mit 2.0 (Akku-Steuerung 0.57.1) · Paket 1.73.1
Nach dem Update: Seite neu laden. Keine Helfer, keine Blueprints, kein Neustart.

- **„Zurücksetzen“ ohne das Skript `script.reset_charging`:** Seit 1.73.0 stellt die Karte dann den Speicher-Steuermodus selbst auf „auto“.
  Bei zwei Wechselrichtern konnte sie dabei den falschen nehmen. Jetzt stellt sie nur um, wenn es genau einen gibt. Sonst steht dort, dass du
  ihn am richtigen Wechselrichter von Hand auf „auto“ stellen sollst. Die Rückfrage sagt jetzt auch, was wirklich passiert.
  Mit dem Skript bleibt alles wie bisher.
- **„Alles zurücksetzen“** (ohne 2.0) hält sich an dieselbe Regel. Steht bei zwei Wechselrichtern einer noch auf Laden oder Entladen, sagt
  die Karte das; umstellen musst du ihn selbst, wenn es kein Skript gibt.
- **Warnung „Der Wechselrichter lädt weiter aus dem Netz“ (mit 2.0):** Sie konnte vom falschen Wechselrichter kommen oder von der
  Auswahl, die 2.0 beim Test mit SMA oder Kostal anlegt. Beides zählt nicht mehr. Bei mehreren Wechselrichtern warnt die Karte nur, wenn
  die Register-Sensoren in der Kartenkonfiguration stehen.
- **Fahrplan, wenn 2.0 nur beobachtet:** Steht der Akku-Modus von Hand auf „Laden aus Netz“ oder „Entladen“, beendet das niemand – der
  Zeitplan setzt so lange aus. Die Karte sagte stattdessen „hält bis …“. Dasselbe gilt nach einem fälligen Vollladen.
- **„Vollladen fällig (lädt derzeit nicht)“** stand in „Demnächst“ einen Tag zu spät.
- **Statuszeile des Zeitplans:** Ist das Ziel zum Beginn schon erreicht, hält der Zeitplan nur. „Bekommt keinen Befehl“ stand dort zu Unrecht.
- **Laden & Halten, wenn der Wechselrichter ungesteuert weiterlädt:** Die Kurve hörte nach der Höchstdauer auf zu steigen. Jetzt läuft sie bis 100 %.
- **Vollladen „Nachts / Tagsüber“:** Kennt die Karte die Prüfzeit nicht (etwa, weil 2.0 sie nicht mitschickt), tat ein
  Tipp auf „Nachts“ nichts. Jetzt stellt er 01:00 ein.
- **BMS-Log, `byd_bmslog.py import`:** Be Connect bietet zwei Dateien an. Aus der übersetzten („Historical Info“) entstanden leere Einträge.
  Jetzt lehnt das Skript sie ab und nennt die richtige („Historical Data“). Ist eine von mehreren Dateien unbrauchbar, speichert es nichts.
  Einträge, die schon leer in der Datenbank stehen, bleiben dort.
- **Geprüft:** mit den echten Kartenfunktionen und im Browser an einem Wegwerf-Home-Assistant 2026.12 mit echtem 2.0 und
  nachgebautem Wechselrichter; der zweite Wechselrichter ist der Karte dabei nur untergeschoben. Gegenversuche mit 1.73.0 zeigen die
  Fehler. Nicht an einer echten Anlage mit zwei Wechselrichtern geprüft.

## Netzladen in der Statistik, Akku-Steuerung mit 2.0 (PV-Auswertung 0.13.0, PV-Statistik 0.8.0, Akku-Steuerung 0.57.0) · Paket 1.73.0
Nach dem Update: Seite neu laden. Keine Helfer, kein Neustart. Wer den Wochenbericht benutzt: **Blueprints aktualisieren** (Akku-Steuerung →
„Blueprints aktualisieren“). Für die Akku-Steuerung hat das Zeit: Der neue Stand ändert nur etwas, wenn der Helfer „Akku-Modus“ fehlt.

- **Autarkie an Tagen mit Netzladen:** Die Tagesansicht der neuen Ansicht zählte jede Entladung des Akkus als eigenen Strom, auch wenn er
  vorher aus dem Netz geladen wurde. Monat, Jahr und die klassische Karte rechneten anders – derselbe Tag zeigte zwei Werte. Jetzt gilt
  überall: **(Verbrauch − Netzbezug) ÷ Verbrauch**, nie unter 0. Auch ohne Netzladen weicht die Tagesansicht meist um 0–2 Punkte,
  selten bis 6, von bisher ab: Jetzt zählt jeder Netzbezug, auch wenn im selben Abschnitt Sonne in den Akku oder ins Netz ging. Monat,
  Jahr, die klassische Karte und die Euro-Beträge bleiben gleich.
- **Neuer Hinweis in der Tagesansicht:** „… kWh gingen aus dem Netz in den Akku. Sie zählen als Netzbezug, nicht als eigener Strom.“ Er steht
  in der neuen Ansicht unter „Woher der Strom kam“, in der klassischen unter der Grafik.
- **Neue Ansicht, Akku:** Die 24-Stunden-Kurve fehlte, wenn der Ladestand-Sensor von byd_hvs anders heißt als üblich (umbenannt oder
  mit Seriennummer im Namen). Jetzt nimmt sie den gefundenen Sensor, wie die übrige Karte.
- **Akku-Steuerung, nur mit 2.0 (BYD HVS/HVM Manager):** Steht dessen Akku-Steuerung auf „Nur beobachten“, behauptete die Karte „Der Akku
  lädt aus dem Netz“, obwohl der Wechselrichter keinen Befehl bekam. Jetzt steht dort „Würde aus dem Netz auf 90 % laden“, die Kacheln sagen
  „nur beobachtet“, der Fahrplan rechnet kein Netzladen, und die Rückfrage vor dem Start weist darauf hin. Dasselbe gilt, wenn die
  Akku-Steuerung in 2.0 aus ist und auch keine Automation den Akku-Modus bedient. Steuert noch die alte
  oder eine eigene Automation den Akku-Modus, bleibt alles wie bisher.
- **Neue Warnung „Der Wechselrichter lädt weiter aus dem Netz“ (mit 2.0):** Wird die alte Automation mitten im Laden ausgeschaltet und 2.0
  beobachtet nur, beendet das Laden niemand mehr. Die Karte sagt das jetzt deutlich, rechnet im Fahrplan bis 100 % weiter und bietet
  „Zurücksetzen“ an. Das geht auch ohne das Skript `script.reset_charging`: Dann stellt die Karte den Speicher-Steuermodus auf „auto“.
- **Prüfzeit des Vollladens:** Wer sie nicht in der Karte stellt, sondern in der Automation (Eingabe „Prüfzeit“), sah in der Karte trotzdem
  01:00. Jetzt zeigt sie die Zeit der Automation. Mit 2.0 zeigt sie die Zeit aus dessen Dialog, sobald 2.0 sie mitschickt. Ein
  Tipp auf „Nachts“ oder „Tagsüber“ ändert nichts mehr, wenn die Hälfte schon gilt; beim Zurückwechseln gilt wieder die Zeit aus Automation
  oder Dialog.
- **Fälliges Vollladen, wenn nichts lädt:** Ist keine Automation dafür an oder beobachtet 2.0 nur, nannten „Demnächst“ im Fahrplan und die
  Statuszeile trotzdem eine Uhrzeit. Jetzt steht dort „Vollladen fällig (lädt derzeit nicht)“.
- **Zeitplan und Laden & Halten, wenn 2.0 nur beobachtet:** Beide halten erst, wenn das Ziel erreicht ist, und ohne Laden kommt das nie.
  Der Fahrplan zeichnet deshalb bis zur Reserve weiter fallend, „Demnächst“ sagt „Zeitplan bis … (lädt derzeit nicht)“, und die
  Statuszeile des Zeitplans weist darauf hin.
- **Blueprint „Akku-Steuerung“:** Fehlt der Helfer „Akku-Modus“ (nicht verfügbar oder gelöscht), meldete die Prüfung alle 5 Minuten
  „unavailable beendet: Höchstdauer abgelaufen“. Jetzt bleibt sie still. Geschaltet hat sie dabei nichts.
- **Blueprint „Wochenbericht“:** Endete ein Netzladen, zählte der Bericht den letzten Schritt oft als „Wechselrichter hat aus dem Netz
  nachgeladen“: Der Akku meldet ihn erst einige Sekunden nach dem Wechsel auf „Automatik“. Jetzt zählt er bis 2 Minuten danach zum
  Netzladen. Nachts waren dadurch Anzahl und kWh der Nachladungen falsch, die Kosten nicht; am Tag fehlte der Schritt ganz. Die laufende
  Woche wird nicht nachträglich berichtigt.
- Für die Anzeigen mit 2.0 und die Prüfzeit braucht es einen Administrator, alle anderen sehen es wie bisher. Texte in allen zwölf Sprachen.
- **Geprüft:** Autarkie an 543 nachgestellten Tagen und 40 Tagen einer echten Anlage (Tag und Monatsbalken gleich); Akku-Steuerung im Browser an
  einem Wegwerf-Home-Assistant 2026.12 mit echtem 2.0 und nachgebautem Wechselrichter, mit und ohne alte Automation; der Blueprint
  mit entferntem Helfer unter 2026.12 und 2024.11. Wochenbericht mit alter und neuer Fassung nebeneinander unter 2026.12 und 2024.11
  und am Verlauf einer echten Anlage nachgezählt. Gegenversuche mit 1.72.0 zeigen die Fehler. Die Anzeigen mit 2.0 sind nicht an
  einer echten Anlage geprüft.

## Ladestand mit einer Kommastelle (Akku-Steuerung 0.56.0, Akku-Zellen 0.54.0, PV-Auswertung 0.12.0, Dashboard „BYD Akku“ 0.4.3) · Paket 1.72.0
Nach dem Update: Seite neu laden. Keine Blueprints, keine Helfer, kein Neustart.

- **Der Ladestand zeigt jetzt von selbst eine Kommastelle, wenn es Zehntel gibt** – in der Kachel der Akku-Zellen, groß oben in
  der Akku-Steuerung und in der Akku-Karte der neuen Ansicht. Volle 100 % stehen weiter ohne Komma.
- **Woher die Zehntel kommen:** byd_hvs meldet den Ladestand des Akkus nur in ganzen Prozent, den des Turms aber in Zehnteln. Bei
  einem Turm kommt die Kommastelle von dort; die ganze Zahl davor bleibt immer die des Akkus. Ein eigener `soc_entity` (etwa der
  des Wechselrichters) zeigt seine Zehntel selbst.
- **Ganze Prozent bleiben,** wo es keine Zehntel gibt: bei mehreren Türmen (wie der Akku daraus den Gesamtwert bildet, ist nicht
  bekannt), ohne den Turm-Sensor, in der 24-Stunden-Kurve und bei „Tag abspielen“ mit byd_hvs.
- **`soc_decimals`** gilt jetzt auch für die Kachel der Akku-Zellen und hat immer Vorrang: `0` = ganze Prozent wie bisher, `1` oder `2`
  = so viele Stellen. Das Formular des Dashboards „BYD Akku“ erklärt es in allen zwölf Sprachen.
- **Nur die Anzeige ändert sich.** Ziele, Reserve, Bremsen, Prognose und Automationen rechnen weiter mit dem Ladestand wie bisher.
- **Modul-Fenster:** „SOC (BMS)“ springt nicht mehr zwischen „63,4 %“ und „64 %“, sondern zeigt auch „64,0 %“.
- **Geprüft:** die Regel an acht Tagen echtem Verlauf einer Anlage mit einem Turm (nie ein Widerspruch zum Ladestand des Akkus, kein
  Hin- und Herspringen, auch wenn der Turm-Sensor kurz ausfällt), alle Anzeigen im Browser mit simuliertem Akku von 320 px Breite
  an. An einer Anlage mit mehreren Türmen nicht ausprobiert.

## Umzug auf 2.0: alte Automation steuert, 2.0 beobachtet (Akku-Steuerung 0.55.4) · Paket 1.71.4
Nach dem Update: Seite neu laden. Keine Blueprints, keine Helfer, kein Neustart. Mit 1.x allein ändert sich nichts.

- **Nur mit 2.0 (BYD HVS/HVM Manager), beim Umzug:** Steht das Menü von 2.0 auf „Nur beobachten“ und ist die alte Automation
  noch an – so beginnt der Umzug laut Anleitung von 2.0 –, meldete die Karte „2.0 auf Beobachten – schaltet nicht“, obwohl
  die alte Automation weiter steuert. Jetzt bleiben Statuszeile, Übersicht und Kompaktansicht normal; in der Detailansicht
  steht grau **„Alte Automation steuert, 2.0 beobachtet“** mit den Schritten zum Umstellen. Ist die alte Automation aus und
  2.0 beobachtet noch, warnt die Karte wie bisher.
- **Fahrplan:** Er rechnet Vollladen und Zeitplan jetzt mit, solange die alte Automation sie ausführt – auch wenn 2.0 schon auf
  „Aktiv“ steht und nur wegen der alten Automation beobachtet. Bisher fehlte der Zeitplan ganz und das Vollladen in der Rechnung.
- **Vollladen nach einem Fehlversuch:** Solange die alte Automation an ist, zählen ihre Tage (Feineinstellung, sonst 3), nicht „Neuer
  Versuch“ aus dem 2.0-Dialog.
- **Zwei alte Automationen derselben Funktion:** „Mehrere Automationen an – schalten doppelt“ erscheint jetzt auch, während 2.0
  beobachtet.
- **Lastspitzen:** Fehlt in 2.0 nur das „Netzziel“, nennt der Hinweis jetzt „Spitzen kappen“ statt „Einspeisen“.
- Texte in allen zwölf Sprachen.
- **Geprüft:** im Browser an einem Wegwerf-Home-Assistant 2026.12 mit echtem 2.0 (Stand von main) und den echten Blueprints von
  1.x: 2.0 beobachtet mit und ohne alte Automation, 2.0 „Aktiv“ mit alter Automation, zwei alte Automationen, Menü „Aus“,
  Lastspitzen mit „Spitzen kappen“, Karte auf jeder Stufe, ohne Administrator. Gegenversuch mit 0.55.3 zeigt den Fehler.

## Lastspitzen sagen, welche Automation fehlt; Feineinstellungen unter 2.0 (Akku-Steuerung 0.55.3) · Paket 1.71.3
Nach dem Update: Seite neu laden. Keine Blueprints, keine Helfer, kein Neustart.

- **Lastspitzen:** „Spitzen kappen“ braucht eine zweite Automation, aus dem Blueprint `fronius_akku_netzziel.yaml`. Fehlte nur
  sie, stand dort „Keine Automation – schaltet nichts“ – wie ganz ohne Automation, obwohl das Zählen und „Netzladen
  begrenzen“ liefen. Jetzt steht dort **„Spitzen kappen: Automation fehlt“**, und der Hinweis nennt den Blueprint. Ohne
  „Spitzen kappen“ gibt es wie bisher keine Meldung. Die Anleitungen (DE/EN) sagen es jetzt auch bei „Spitzen kappen“ und
  in der Fehlersuche.
- **Feineinstellungen, nur mit 2.0 (BYD HVS/HVM Manager):** Ohne alte Automation stand dort „Keine Automation aus dem Blueprint
  gefunden …“. Unter 2.0 gibt es keine Blueprints mehr; jetzt nennt der Hinweis den Weg zum Dialog von 2.0. Stehen im Helfer
  der Karte noch Werte, die früher in der Karte geändert wurden, nennt er sie: Sie gehen in 2.0 vor, auch wenn im Dialog etwas
  anderes steht. Mit alter Automation bleiben die Regler; mit 1.x ändert sich nichts.
- Texte in allen zwölf Sprachen.
- **Geprüft:** im Browser an einem Wegwerf-Home-Assistant 2026.12 mit den echten Blueprints (keine, nur die erste, nur die
  zweite, beide, zweite ausgeschaltet) und mit echtem 2.0 (Stand von main): alle acht Feineinstellungen, alte Werte im
  Helfer, eigener Helfer in 2.0, mit und ohne alte Automation. Gegenversuch mit 0.55.2 zeigt den alten Text.

## Unter 2.0: „Neuer Versuch“ aus dem Dialog von 2.0 (Akku-Steuerung 0.55.2) · Paket 1.71.2
Nach dem Update: Seite neu laden. Keine Blueprints, keine Helfer, kein Neustart.

- **Nur mit 2.0 (BYD HVS/HVM Manager):** Nach einem Fehlversuch beim Vollladen rechnet die Karte den nächsten Versuch jetzt
  mit den Tagen aus dem 2.0-Dialog „Vollladen“ → „Neuer Versuch“, wenn in ihren Feineinstellungen kein eigener Wert steht.
  Bisher nahm sie dann 3 Tage, 2.0 selbst aber den Wert aus dem Dialog – die Zeile „neuer Versuch am …“, die Kurve und
  „Demnächst“ konnten daneben liegen. Reihenfolge wie beim Wächter in 2.0: Feineinstellung, dann 2.0-Dialog, dann 3.
- Braucht 2.0 ab 2.0.0b15; ältere Fassungen melden den Wert nicht, dann bleibt es bei 3. Den Wert von 2.0 bekommt die Karte
  nur bei Administratoren (wie alle Angaben von 2.0); für andere Benutzer bleibt es bei 3.
- Mit 1.x ändert sich nichts.
- **Geprüft:** an einem Wegwerf-Home-Assistant 2026.12 mit echtem 2.0 (Stand von main): 2.0 meldet 3, die Karte rechnet 3;
  im 2.0-Dialog 5 bzw. 14 eingestellt, die Karte rechnet 5 bzw. 14; ein Feinwert geht vor; ohne Administrator 3. Dazu die
  Rechnung der Karte einzeln (ältere 2.0 ohne Wert, ungültige Werte, Neuladen von 2.0) und unter 1.x der Prüfstand von 1.71.1.

## Datum ohne Absturz der Mac-App, Vollladen nach einem Fehlversuch (Akku-Steuerung 0.55.1, Akku-Zellen 0.53.1) · Paket 1.71.1
Nach dem Update: Seite neu laden und **Blueprints aktualisieren** (Zeitplan, Winter-Schonung, Ausgleichs-Halten). Keine
Helfer, kein Neustart.

- **Datumsfelder ohne Absturz der Mac-App:** „Halten bis“ (Laden & Halten) und das Ende in den Akku-Zellen („Modul
  nachrüsten“ → Anfahren und halten) sind jetzt Zahlenfelder (Tag, Monat, Jahr, Stunde : Minute) statt des Datumsfelds
  des Browsers. Dieses kann in der **Home-Assistant-App am Mac** eine Datumsauswahl öffnen, die es dort nicht gibt, und
  die App abstürzen lassen – ein Absturzbericht zeigt genau diese Auswahl. Damit ist im Paket kein Datums- oder
  Uhrzeitfeld des Browsers mehr.
- Reihenfolge und Trennzeichen wie in Home Assistant eingestellt (Profil → Datumsformat, sonst wie die Sprache: 21.12.2026,
  12/21/2026 …). Nach zwei Ziffern springt es zum nächsten Feld, ebenso mit Punkt oder Strich. Übernommen wird beim
  Verlassen oder mit Enter, nur ein gültiges Datum (den 31.02. gibt es nicht); Unvollständiges zeigt wieder den alten
  Wert. Die Schnellwahl +6/+12/+24 h bleibt.
- **Sperre mitgerechnet:** Wird der Akku beim Vollladen nicht voll, startet der Wächter erst nach „Neuer Versuch“ wieder
  (Feineinstellungen, Standard 3 Tage). Zeitplan, Winter-Schonung und Ausgleichs-Halten wussten das nicht: Sie hielten das
  Vollladen weiter für fällig und setzten in den Nächten dazwischen umsonst aus. Jetzt rechnen sie wie der Wächter zur
  Prüfzeit (Prüfzeit − Start des Fehlversuchs ≥ „Neuer Versuch“). Das war schon vor 1.70.0 so.
- **Woher die Tage kommen:** aus den Feineinstellungen der Karte („Neuer Versuch frühestens nach“), sonst aus der neuen
  Eingabe „Neuer Versuch des Vollladen-Wächters“ der drei Automationen (Vorgabe 3, wie im Wächter). Wer den Wert nur in der
  Automation des Wächters geändert hat, stellt ihn am besten in den Feineinstellungen der Karte ein – dann rechnen alle mit
  demselben Wert; die Karte selbst kennt nur diesen.
- **Karte:** Die Zeile beim Vollladen sagt dann „letzter Versuch nicht voll, neuer Versuch am … um …“ statt „lädt um …“.
  Kurve und „Demnächst“ rechnen das Vollladen erst ab dann. Auf „Nur erinnern“ bleibt alles wie bisher; der Wächter erinnert
  dort ohne Sperre.
- **Geprüft:** an einem Wegwerf-Home-Assistant 2026.12. Die Vorlage „Vollladen will laden“ aller drei Blueprints wurde gegen
  echte Helfer gerendert, 14 Fälle. Darunter waren der Fehlversuch gestern, Sperren, die genau, 1 s nach und 1 h vor der
  Prüfzeit enden, „Neuer Versuch“ aus den Feineinstellungen (5, 1, Unsinn → 3) und aus der Eingabe der Automation (1),
  ohne Merker und ein erfolgreicher Versuch.
  Die Karte wurde mit 8 dieser Fälle geprüft (Startzeit, Zeile, Kurve, „Demnächst“), dazu „Nur erinnern“. Der Wächter lief an echten
  Prüfzeiten gegen die Vorhersage: genau 3 Tage → startet, 30 s weniger → gesperrt, „Neuer Versuch“ 1 → startet. Dazu die
  Prüfstände von 1.70.x und Zeitplan bzw. Winter-Schonung/Ausgleichs-Halten mit Vollladen (als echte Automationen).
- **Geprüft (Datum):** im echten Browser mit Tastatureingaben, an einem Wegwerf-Home-Assistant 2026.12. „Halten bis“ zeigt
  den Helfer; Klicken ohne Änderung schreibt nichts; Getipptes wird gesetzt, ohne zurückzuspringen; 31.02. und eine leere
  Minute schreiben nichts; +6 h; Tippen und gleich „Starten …“ klicken öffnet die Rückfrage (der Klick geht nicht
  verloren); Karte, Seite und Handy (Schrift 16 px, kein Zoom). Akku-Zellen: Vorgabe, Tippen und gleich „starten“ zeigt die
  Rückfrage mit dem getippten Ende, 31.02. ändert nichts. Das Feld selbst in den Reihenfolgen Tag/Monat/Jahr,
  Monat/Tag/Jahr und Jahr-Monat-Tag, mit Schaltjahr und zweistelligem Jahr. In der Mac-App selbst ist es noch nicht
  angetippt.

## Alle Uhrzeitfelder ohne Absturz der Mac-App (Akku-Steuerung 0.55.0) · Paket 1.71.0
Nach dem Update: Seite neu laden. Keine Blueprints, keine Helfer, kein Neustart.

- **Wie beim Vollladen in 1.70.2** sind jetzt auch die übrigen Uhrzeitfelder der Akku-Steuerung zwei Zahlenfelder
  (Stunde : Minute) statt des Uhrzeitfelds des Browsers, das die **Home-Assistant-App am Mac** abstürzen lassen kann:
  Zeitplan „Beginn / Ende“ beim Bearbeiten, das Zeitfenster bei „Einspeisen“ und die Uhrzeiten in den Feineinstellungen
  (Prüfzeit des Vollladens, Beginn und Ende der Kalibrierhilfe).
- Am Handy kommt statt des Drehrads die Zifferntastatur. Nach zwei Ziffern (oder 3–9) springt es zur Minute; gespeichert
  wird beim Verlassen oder mit Enter, nur wenn sich etwas geändert hat. Ungültiges oder Leeres zeigt wieder den alten Wert.
- Noch das Feld des Browsers haben „Halten bis“ (Laden & Halten) und das Ende in den Akku-Zellen (Datum und Uhrzeit):
  ob diese am Mac ebenso abstürzen, ist nicht geprüft.
- **Geprüft:** an einem Wegwerf-Home-Assistant 2026.12 im echten Browser mit Tastatureingaben: Zeitplan-Editor (Beginn
  04:15 getippt, Ende geleert → alter Wert, Übernehmen speichert 04:15), Prüfzeit in den Feineinstellungen (Klick ohne
  Änderung schreibt nichts, 02:30 gespeichert ohne Zurückspringen, Vollladen-Zeile zeigt dasselbe), Zeitfenster
  „Einspeisen“ (05:45 gespeichert, geleert → nichts gespeichert); kein reines Uhrzeitfeld des Browsers mehr in der
  Karte; keine Fehler in der Konsole. Dazu der Prüfstand „Alles zurücksetzen“.

## Vollladen-Uhrzeit: kein Absturz der Mac-App (Akku-Steuerung 0.54.2) · Paket 1.70.2
Nach dem Update: Seite neu laden. Keine Blueprints, keine Helfer, kein Neustart.

- **Absturz behoben:** Ein Klick auf die Uhrzeit beim Vollladen (neu in 1.70.0) ließ die **Home-Assistant-App am Mac**
  abstürzen: Das Uhrzeitfeld des Browsers öffnet dort ein Drehrad, das es am Mac nicht gibt. Die Uhrzeit sind jetzt zwei
  Zahlenfelder (Stunde : Minute) ohne Auswahl des Systems – am Handy mit Zifferntastatur. Nach zwei Ziffern (oder 3–9)
  springt es zur Minute.
- Geschrieben wird erst beim Verlassen beider Felder oder mit Enter, nie ein Zwischenstand. Nur hinein- und hinausklicken
  schreibt nichts; Ungültiges (z. B. Minute 75) oder ein leeres Feld zeigt wieder die eingestellte Uhrzeit.
- **Geprüft:** an einem Wegwerf-Home-Assistant 2026.12 im echten Browser mit Tastatureingaben (Ziffern, Wechsel zur Minute,
  Enter, Verlassen, Buchstaben, ungültige Minute, leeres Feld, Klick ohne Änderung); in der Vollladen-Zeile kein natives
  Uhrzeit- oder Auswahlfeld mehr.

## Zeitplan, Winter-Schonung und Ausgleichs-Halten zählen das Vollladen wie der Wächter (Akku-Steuerung 0.54.1) · Paket 1.70.1
Nach dem Update: Seite neu laden und **Blueprints aktualisieren** (Zeitplan, Winter-Schonung, Ausgleichs-Halten). Keine
Helfer, kein Neustart. Gehört zu 1.70.0.

- **Gleiche Rechnung überall:** Zeitplan, Winter-Schonung und Ausgleichs-Halten setzen aus, wenn der Vollladen-Wächter
  in ihrem Zeitfenster laden will. Sie rechneten „fällig“ noch wie vor 1.70.0 (ab Ladeende) – dann hätte z. B. der
  Zeitplan in der Nacht, in der der Wächter bei „alle 1 Tag“ laden will, nicht ausgesetzt, und der Wächter wäre wegen
  „Laden & Halten läuft“ nicht gestartet. Jetzt zählen sie wie der Wächter ab dem Start seiner letzten Ladung. Neue
  Eingabe „Merker des Vollladen-Wächters“, Vorgabe `input_text.akku_vollladen_merker` – nichts einzustellen.
- **Uhrzeitfeld:** Beim Tippen am Rechner meldet das Feld Zwischenstände; die Karte schreibt erst 1,5 s nach der letzten
  Änderung oder beim Verlassen des Felds. Die neue Uhrzeit springt bis zur Bestätigung durch HA nicht auf die alte zurück.
- **Geprüft:** an einem Wegwerf-Home-Assistant 2026.12: die Vorlage „Vollladen will laden“ aller drei Blueprints gegen echte
  Helfer (1 Tag nach eigener Ladung → setzt aus, PV voll vor 12,5 h oder ohne Merker vor 21 h → nicht, 7 Tage mit Ladeende
  3 h nach der Prüfzeit → setzt aus); das Uhrzeitfeld schreibt keine Zwischenstände und springt nicht zurück. Dazu die
  Prüfstände Zeitplan + Vollladen und Winter-Schonung/Ausgleichs-Halten + Vollladen mit den neuen Blueprints.

## Vollladen: Uhrzeit selbst einstellen, ab 1 Tag (Akku-Steuerung 0.54.0) · Paket 1.70.0
Nach dem Update: Seite neu laden und **Blueprints aktualisieren** (Vollladen-Wächter). Keine Helfer, kein Neustart.

- **Eigene Uhrzeit:** Im Abschnitt „Vollladen“ ist die Uhrzeit neben „Nachts / Tagsüber“ jetzt ein Feld – jede Uhrzeit
  geht. Sie landet wie bisher in den Feineinstellungen (Feld `u` in „Akku Vollladen Werte“); der passende Knopf leuchtet
  mit (20–6 Uhr „Nachts“). „Nachts“ und „Tagsüber“ setzen wie bisher 01:00 bzw. die Zeit nach der Kalibrierhilfe.
- **Ab 1 Tag:** „Spätestens alle … Tage“ geht jetzt ab 1 Tag (neue Helfer 1–60). Unter 7 Tagen steht ein Hinweis: im
  Winter lädt er dann oft aus dem Netz auf 100 %. Steht der vorhandene Helfer „Akku Vollladen alle“ noch auf 7–60,
  bietet die Karte Admins **„Ab 1 Tag erlauben“** an – das senkt nur die Untergrenze, der Rest bleibt. Bei Helfern aus
  YAML steht stattdessen, wo `min: 1` hingehört.
- **Wächter zählt ab dem Start seiner Ladung:** Hat der Wächter selbst voll geladen, zählen die Tage jetzt ab dem Start
  dieser Ladung (30 min Spielraum), nicht ab ihrem Ende. Bisher kam die nächste Ladung darum meist einen Tag später als
  eingestellt (bei 7 Tagen am 8. Tag), bei 1 Tag nur jede zweite Nacht. Ist der Akku durch PV voll geworden, zählt wie
  bisher dieser Zeitpunkt.
- **Neuer Versuch nur nach einem Fehlversuch gesperrt:** „Neuer Versuch frühestens nach … Tagen“ (Standard 3) galt
  bisher auch nach einer erfolgreichen Ladung – bei weniger Tagen als dieser Sperre wäre seltener geladen worden als
  eingestellt. Jetzt nur, wenn der Akku beim letzten Versuch nicht voll wurde. Karte (fällig ab, Vorschau) rechnet gleich.
- Meldungen und Logbuch sagen „seit 1 Tag“, „jeden Tag“ und „in 1 Tag“ statt „1 Tagen“ / „alle 1 Tage“; der
  Bestätigungstext der Karte hat die richtigen Mehrzahlformen (auch Tschechisch, Slowakisch, Slowenisch).
- **Geprüft:** an einem Wegwerf-Home-Assistant 2026.12 im echten Browser: Uhrzeit 02:37 und 14:05 landen im Feld `u`
  (andere Feinwerte bleiben), der Knopf folgt, „Nachts“/„Tagsüber“ wie bisher, leeres Feld ändert nichts; „Ab 1 Tag
  erlauben“ an einem umbenannten Helfer aus der Oberfläche (nur die Untergrenze ändert sich), YAML-Helfer nur mit
  Hinweis, ohne Admin-Recht kein Knopf. Der Wächter an echten Prüfzeiten: 1 Tag nach eigener Ladung → startet, nach
  Fehlversuch → Sperre greift, durch PV voll vor 12,5 h → nicht fällig, „Nur erinnern“ → „seit 1 Tag … jeden Tag“,
  7 Tage mit Ladeende 3 h nach der Prüfzeit → am 7. Tag. Dazu die Prüfstände „Alles zurücksetzen“ und Fahrplan.

## Unter 2.0 mit SMA, Kostal oder Sungrow: „Mit … nicht möglich“ (Akku-Steuerung 0.53.0) · Paket 1.69.0
Nach dem Update: Seite neu laden. Keine Blueprints, keine Helfer, kein Neustart. Ohne 2.0 und mit Fronius ändert sich
nichts.

- **Unter 2.0 (BYD HVS/HVM Manager) mit einem anderen Wechselrichter** zeigte die Karte Texte, die nur für Fronius
  stimmen: Laden & Halten „Notstromreserve nicht gefunden (fronius_modbus mit Web-Zugang nötig)“, bei Zeitplan, Reserve
  nachführen, Entlade-Bremse, Winter-Schonung, Ausgleichs-Halten, Lade-Bremse, Kalibrierhilfe und Einspeisen „2.0 nicht
  bereit“. Diese Funktionen brauchen eine Entität, die nur ein Fronius hat. Ab der Fassung von 2.0, die das meldet, zeigt
  die Karte **„Mit SMA nicht möglich – schaltet nichts“** (bzw. Kostal, Sungrow): auf Stufe „Aus“ grau zur Auskunft,
  sonst orange mit Chip und Hinweis. Laden & Halten zeigt „Mit SMA nicht möglich – 2.0 schaltet Laden & Halten nicht“,
  der Knopf ist gesperrt.
- **Nur beobachten:** Beobachtet 2.0 eine Funktion auf „Aktiv“ nur, weil die Steuer-Entitäten dieses Wechselrichters
  nicht schreiben, heißt es „Mit SMA nur beobachten – schaltet nicht“ statt „2.0 auf Beobachten“.
- **Sungrow ohne Speicher-Steuermodus:** alle Funktionen „Mit Sungrow nicht möglich“, dazu der Hinweis, dass die
  Modus-Knöpfe nichts schalten.
- Ohne Admin-Recht (2.0 gibt den Stand nur Admins) heißt es unter 2.0 ohne Notstromreserve und ohne fronius_modbus
  neutral „Notstromreserve nicht gefunden – Laden & Halten schaltet nicht“; mit fronius_modbus bleibt der Text wie bisher.
- **Geprüft:** an einem Wegwerf-Home-Assistant 2026.12 mit 2.0 und nachgebautem SMA- bzw. Sungrow-Wechselrichter (ohne
  fronius_modbus): Stufe „Aus“ grau ohne Hinweis, Stufe an orange mit Chip und Hinweis, Laden & Halten gesperrt,
  Steuerung/Vollladen/Sanftes Netzladen/Lastspitzen/Lade-Grenze unberührt, „nur beobachten“ bei Sanftes Netzladen „Aktiv“,
  Englisch, ohne Admin-Recht (mit und ohne fronius_modbus); mit Fronius alles wie bisher. Dazu die Prüfstände „Alles zurücksetzen“ (ohne und mit 2.0)
  und Fenster „Paket“.

## Kleinere Akkus: Lösen auf die Bezugsleistung des Akkus (Akku-Steuerung 0.52.0) · Paket 1.68.0
Nach dem Update: Seite neu laden. Wer Lade-Bremse, Kalibrierhilfe oder Sanftes Netzladen benutzt: **Blueprints
aktualisieren** (sonst gilt das Neue nicht). Keine Helfer, kein Neustart. Bei 12,8 kW Bezugsleistung ändert sich nichts.

- **Lade-Bremse und Kalibrierhilfe:** Beim Lösen setzen sie die PV-Ladebegrenzung bzw. die Entladebegrenzung auf die
  „Freigabeleistung“ bzw. „Entladebegrenzung beim Lösen“, Vorgabe 12800 W. Die Zahlen von fronius_modbus lassen aber
  höchstens die Bezugsleistung des Akkus zu (WChaMax). Bei kleineren Akkus lehnte Home Assistant den Wert deshalb ab
  (Fehler im Protokoll), die Zahl blieb auf dem gebremsten Wert stehen. Der Steuermodus ging trotzdem auf „auto“, dort
  gelten wieder 100 %. Jetzt schreiben beide höchstens den Höchstwert der Zahl. Ebenso **Sanftes Netzladen**, wenn es
  die Netz-Ladeleistung zurückstellt. Die Beschreibung der Eingabe sagt jetzt: Bezugsleistung des Akkus, nicht die des
  Wechselrichters.
- **Akku-Steuerung:** Die Karte rechnete die Raten InWRte/OutWRte (Prozent) immer mit 12,8 kW in kW um, z. B.
  „lädt zwangsweise mit bis zu 6,4 kW“ statt 5,12 kW bei einem Akku mit 10,24 kW. Jetzt nimmt sie den Höchstwert der
  Zahlen von fronius_modbus (PV-Ladebegrenzung, Entladebegrenzung, Netz-Lade-/Entladeleistung), sonst 12800 W. Ein
  eigener Wert `max_power_w` in der Kartenkonfiguration geht weiter vor – außer `max_power_w: 12800`: So stand die Zeile
  bisher als „Standard“ im Beispiel der Anleitung, sie gilt jetzt wie ohne Zeile.
- **Geprüft:** an einem Wegwerf-Home-Assistant 2026.12 mit nachgebautem Wechselrichter, Höchstwert 10240 und 12800 W:
  Lade-Bremse, Kalibrierhilfe und Sanftes Netzladen stellen auf den Höchstwert (vorher blieb die Zahl stehen), die Karte
  zeigt 5,12 kW (auch mit `max_power_w: 12800`), ein anderer eigener Wert geht vor, ohne Höchstwert 12800 W; dazu die
  Prüfstände „Alles zurücksetzen“ und Fenster „Paket“.

## „Alles zurücksetzen“ auch unter 2.0 (Akku-Steuerung 0.51.0) · Paket 1.67.0
Nach dem Update: Seite neu laden. Keine Blueprints, keine Helfer, kein Neustart. Ohne 2.0 ändert sich nichts.

- **Unter 2.0 (BYD HVS/HVM Manager)** war der Knopf „Alles zurücksetzen“ auf der Seite „Steuerung“ seit 1.46.1
  ausgeblendet: Die Karte konnte nicht sehen, ob 2.0 noch aufräumt. Ab der Fassung von 2.0, die selbst zurücksetzen kann
  (dort am Gerät der Knopf „Alles zurücksetzen“), ist er wieder da und startet den Ablauf von 2.0. Die Regeln sind
  dieselben (was läuft, endet; Stufen „Aktiv“ → „Aus“; Lade-Bremse, Lade-Grenze und Entlade-Bremse bleiben; bei Notstrom
  gesperrt), aber der Ablauf läuft in Home Assistant: Die Endkontrolle läuft auch bei geschlossener Seite, 2.0 schreibt
  das Logbuch und schaltet auch „Netzladen nach Strompreis“ ab. Den Wechselrichter stellt 2.0 nur über seine
  Akku-Steuerung zurück, wenn die auf „Aktiv“ steht – das sagt die Rückfrage dann dazu.
- Die Karte zeigt den Stand von 2.0 („Setzt zurück … wartet noch auf …“, „Zurückgesetzt um …“, „nicht alles
  zurückgesetzt …“), auch wenn der Ablauf am Gerät gestartet wurde, und schreibt selbst nichts. Lehnt 2.0 ab (Notstrom),
  steht das orange da. Nur für Admins (auch mit `admin_only: false`, weil 2.0 nur Admins zurücksetzen lässt). Ältere
  Fassungen von 2.0 können das nicht: Dann bleibt der Knopf weg wie bisher. 12 Sprachen.
- **Geprüft:** an einem Wegwerf-Home-Assistant 2026.12 mit der lokalen Fassung von 2.0 (Laden & Halten hält, Stufen
  „Aktiv“, Start in der Karte; Start am Gerät mit Neuladen mitten im Lauf; „nicht alles“; Notstrom; kein Admin;
  Englisch; ältere 2.0 ohne den Knopf) und der Prüfstand „Alles zurücksetzen“ ohne 2.0.

## Unter 2.0: Links in die Anleitung von 2.0, alte Begleit-Integration im Fenster „Paket“ (Akku-Zellen 0.53.0, Akku-Bilanz 0.6.2, Akku-Steuerung 0.50.1, Dashboard 0.4.2) · Paket 1.66.0
Nach dem Update: Seite neu laden. Keine Blueprints, keine Helfer, kein Neustart. Ohne 2.0 ändert sich nichts.

- **Links unter 2.0:** Ist 2.0 (BYD HVS/HVM Manager) eingerichtet, führen die Anleitungs-Links der Karten in die
  Anleitung von 2.0 (Repository `ha-byd-hvs-hvm-manager`) statt in die von 1.x: Akku-Zellen („byd_hvs einrichten“,
  „Installieren und einrichten“, „Wenn etwas nicht klappt“), Akku-Bilanz und Akku-Steuerung (Fehlersuche; fehlende
  Helfer → Abschnitt „Akku-Steuerung“) und der Link „Dokumentation“ des Dashboards „BYD Akku“ beim Hinzufügen.
- **Fenster „Paket“ unter 2.0:** Die Begleit-Integration von 1.x (`byd_hvs_logger`) stand nach dem Umzug grau als
  „geladen, aber ohne Entitäten“. Jetzt: *von 2.0 ersetzt – deaktiviert lassen, nicht löschen (für den Weg zurück zu
  1.x)*. Läuft sie noch mit Entitäten neben 2.0 (dann lesen zwei Stellen das BMS-Log), steht sie orange: *deaktivieren,
  nicht löschen*. Ist sie nicht installiert, fehlt die Zeile. 12 Sprachen.
- **Geprüft:** Simulation mit und ohne 2.0, Deutsch und Englisch (alle Links, alle drei Fälle der Zeile, Kopiertext);
  die Ziel-Abschnitte gibt es in der veröffentlichten Anleitung von 2.0; dazu der Prüfstand des Fensters „Paket“ an
  einem Wegwerf-Home-Assistant 2026.12.

## Fenster „Paket“: Hinweis unter 2.0 statt „mehrfach geladen“ (Akku-Zellen 0.52.0) · Paket 1.65.0
Nach dem Update: Seite neu laden. Keine Blueprints, keine Helfer, kein Neustart.

- Unter **2.0 (BYD HVS/HVM Manager)** mit noch installiertem **Karten-Paket von 1.x** lädt der Browser jede Karte
  zweimal: einmal aus 2.0, einmal aus dem Paket von 1.x. Das Fenster „Paket“ zeigte dann jede Karte orange als
  „mehrfach geladen – Ressourcen prüfen“, und der Knopf „Paket“ bekam einen Punkt. Das sah wie ein Fehler aus.
- Jetzt erkennt Akku-Zellen den Fall an der Lade-Datei von 2.0 (sie merkt sich die Meldung des Pakets von 1.x) und an
  der eingerichteten Integration von 2.0. Oben steht ein grauer Hinweis: Das Karten-Paket von 1.x ist noch installiert
  und kann weg – Marketplace → „HA BYD HVS/HVM Logger – Karten“ → Deinstallieren (von Hand unter `/local`
  eingetragen: die Ressource `ha-byd-hvs-hvm-logger.js` löschen), danach die Seite ganz neu laden. Die Karten stehen grau
  als „zweimal geladen … auch vom Karten-Paket von 1.x“ und zählen nicht mehr als Punkt (auch nicht am Knopf „Paket“
  der Akku-Steuerung). Der Hinweis steht auch im Text „Für Fehlersuche kopieren“ (ohne Adresse). 12 Sprachen.
- Ohne 2.0 bleibt alles wie bisher. Ebenso orange bleiben: eine Karte, die zusätzlich einzeln eingetragen ist, und ein
  Paket von 1.x vor 1.49.0 (es meldet sich nicht).
- **Geprüft:** Simulation mit der Falle aus der Lade-Datei von 2.0 (wortgleich) in beiden Reihenfolgen (2.0 zuerst,
  1.x zuerst), über den Marketplace und unter `/local`, ohne 2.0, Paket von 1.x vor 1.49.0, dritte Kopie, sonst alles
  in Ordnung, Englisch, Handy-Breite; dazu der Prüfstand des Fensters „Paket“ an einem Wegwerf-Home-Assistant 2026.12.

## Prüfstand: Warnung quittieren (Akku-Steuerung 0.50.0) · Paket 1.64.0
Nach dem Update: Seite neu laden. Keine Blueprints, keine Helfer, kein Neustart.

- **Knopf „Quittieren“** im Prüfstand (Fenster „Automatiken“ und Seite „Steuerung“) neben jeder Automatik mit Warnung:
  Hat sich eine Warnung erledigt, werden die Warnungen bis dahin grau („Warnung an 1 Tag quittiert“). Sie zählen nicht
  mehr fürs Urteil „prüfen“ und färben den Chip „Prüfstand“ nicht mehr rot; in der 7-Tage-Leiste, in der Kurve und im
  Fahrplan bleiben sie grau sichtbar. Eine neue Warnung danach ist wieder rot. **zurücknehmen** macht es rückgängig.
  Bisher half nur, `review: { days: … }` zu verkürzen – das verkürzte den ganzen Prüfstand.
- Gemerkt wird die Zeit der neuesten quittierten Warnung (aus dem Logbuch, also mit der Uhr von Home Assistant) in den
  **HA-Benutzerdaten** (`frontend/set_user_data`, Schlüssel `akku_steuerung_quittiert`): je Benutzer, auf allen
  Geräten, auch ohne Admin-Rechte; andere Benutzer sehen die Warnung weiter rot. Geht das Speichern nicht, bleibt die
  Warnung rot und es steht ein Hinweis da. 12 Sprachen.
- **Geprüft:** Simulation (Quittieren, Neuladen, neue Warnung danach, Stufe „Aus“, Fehler beim Lesen und Schreiben,
  Handy-Breite, Englisch, Seite „Steuerung“) und an einem Wegwerf-Home-Assistant 2026.12 (gespeichert, nach dem
  Neuladen noch quittiert, zurücknehmen; ein Benutzer ohne Admin-Rechte darf seine Benutzerdaten schreiben).

## „Kapazität messen“ per Knopf, Lade-Grenze und Sanftes Netzladen je Turm (Akku-Steuerung 0.49.0, 2 Blueprints, 1 Helfer) · Paket 1.63.0
Nach dem Update: Seite neu laden, **Blueprints aktualisieren** (Lade-Grenze und Sanftes Netzladen) und **Helfer anlegen**
(neu: „Akku Kapazitätstest“). Kein Neustart. Wer beides nicht benutzt, merkt nichts: Ohne den neuen Schalter rechnen
beide Automationen Zahl für Zahl wie bisher.

- **Knopf „Kapazität messen …“** (Seite „Steuerung“, für Admins, unter „Alles zurücksetzen“): Für eine Messung unter
  „Kapazität“ muss der Akku einmal von voll bis leer und gleich wieder voll. Der Knopf stellt nach einer Rückfrage die
  Funktionen, die dabei stören und auf „Aktiv“ stehen (Entlade-Bremse, Kalibrierhilfe, Reserve nachführen,
  Winter-Schonung, Zeitplan, Vollladen, Ausgleichs-Halten, Lastspitzen, Einspeisen), auf „Beobachten“ (Vollladen auf
  „Erinnern“) und merkt sich im neuen Helfer, welche es waren. Die Seite zeigt die vier Schritte mit Haken und erkennt
  voll → leer → wieder voll am Ladestand (auch aus der Statistik, wenn sie zwischendurch zu war). Ist der Akku wieder
  voll, stellt die geöffnete Seite die Stufen zurück – nur, was noch so steht, wie der Test es gestellt hat; sonst der
  Knopf „Stufen zurückstellen“ (auch oben in „Was gerade passiert“). **Home Assistant schreibt dabei nichts an Akku oder
  Wechselrichter**: Die Entladeregel im Wechselrichter und das Laden stellt man weiter selbst ein (Anleitung
  „Kapazität messen“). Gesperrt bei Notstrom, während Laden & Halten läuft und solange eine der Funktionen eingreift.
  „Alles zurücksetzen“ beendet den Test (Stufen bleiben umgestellt). Logbuch-Einträge beim Merker-Helfer. Mit 2.0 nicht
  da; `capacity_test_entity: false` blendet ihn aus. 12 Sprachen.
- **Lade-Grenze je Turm:** Mit mehreren Türmen gibt es in der Karte den Schalter „Grenze je Turm“: „Höchstens“ gilt dann
  je Turm, die Automation nimmt es mal der Anzahl Türme (neuer Eingang „Anzahl Türme“, Standard `sensor.byd_towers`;
  ohne gültigen Wert 1–4 ein Turm), höchstens bis zum Maximum der PV-Ladebegrenzung. Darunter steht, was ein Turm
  allein am Ladeende bekommt (mit C-Rate): Geht ein Turm vor dem anderen vom Link, bekommt der andere die ganze Leistung.
  Mit einem Turm bleibt der Schalter verborgen.
- **Sanftes Netzladen je Turm:** derselbe Schalter als Eingang „Leistung je Turm“ des Blueprints und in den
  Feineinstellungen der Karte (`t` im Werte-Helfer hat Vorrang). Nie mehr als die Leistung der Akku-Steuerung.
- **Geprüft:** beide Blueprints ohne den Schalter gegen 1.62.6 (Lade-Grenze 54, Sanftes Netzladen 42 Fälle, dazu
  14 ganze Abläufe gleich); mit Schalter und 2 Türmen doppelte Leistung, unbekannte/0/7 Türme = 1. Der Knopf im
  Prüfstand (Simulation aller Schritte, 12 Sprachen, Handy) und an einem Wegwerf-Home-Assistant. **Mit zwei echten Türmen
  ist „je Turm“ noch ungeprüft**, ebenso ein ganzer Kapazitätstest mit dem Knopf an einer echten Anlage.

## „Reserve nachführen“: weniger Schreibversuche, wenn der Wechselrichter den Wert nicht annimmt (Blueprint, Akku-Steuerung 0.48.6) · Paket 1.62.6
Nach dem Update: Seite neu laden und **Blueprints aktualisieren** (sonst gilt das Neue nicht). Keine Helfer, kein Neustart.
Wer Reserve nachführen nicht benutzt oder auf „Nur beobachten“ hat, merkt nichts.

- **Nimmt der Wechselrichter die Reserve nicht an**, versucht es die Automation 30 Minuten lang alle 5 Minuten, danach
  einmal je Stunde. Bisher schrieb sie dann bis zu 288-mal am Tag. Ganz aufhören würde sie nicht: Bliebe die Reserve
  stehen, könnte der Wechselrichter aus dem Netz nachladen. Eine geänderte Einstellung oder ein Neustart von Home
  Assistant versucht es sofort; klappt es wieder, geht es normal weiter. Das gilt auch für das Zurückstellen beim
  Ausschalten.
- **Logbuch:** beim ersten Fehler „… – neuer Versuch alle 5 Minuten, nach 30 Minuten nur noch einmal je Stunde“, danach
  je Versuch „… – seit n h, neuer Versuch in einer Stunde“.
- **Karte:** „Wechselrichter nimmt die Reserve seit … nicht an (steht auf …)“ bzw. beim Ausschalten „aus – die alte Reserve
  ließ sich seit … nicht zurückstellen“ (12 Sprachen).
- Solange jedes Schreiben klappt, verhält sich die Automation wie bisher (in 21 Abläufen Logbuch, Schreibvorgänge und
  Merker gleich).

## Fahrplan: fehlende Akku-Zähler aus dem Ladestand geschätzt (Akku-Steuerung 0.48.5) · Paket 1.62.5
Nach dem Update: Seite neu laden. Keine Blueprints, keine Helfer, kein Neustart. Wer die Akku-Zähler richtig in den
Energie-Einstellungen hat, merkt nichts: Die Rechnung bleibt Zahl für Zahl gleich.

- **Schätzung statt „Keine Prognose“:** Fehlt in den Energie-Einstellungen die Entladung an vielen Tagen, stand bisher
  „Keine Prognose“. Ist die Akkugröße bekannt, rechnet die Karte für diese Tage Laden und Entladen jetzt aus dem
  Ladestand (Akkugröße × SoH) und zeigt darunter „Prognose geschätzt: An n der letzten 14 Tage fehlen … Werte des Akkus“
  mit der Bitte, die Zähler zu prüfen (12 Sprachen). Ohne Akkugröße bleibt es bei „Keine Prognose“.
- **Fehlende Ladung erkannt:** Fehlte nur der Ladezähler, galt das Laden des Akkus als Verbrauch des Hauses (mittags viel
  zu hoch). Die Karte erkennt das jetzt am steigenden Ladestand und schätzt die Ladung ebenso. Sprünge des Ladestands
  beim Kalibrieren zählen nicht als Laden.
- **Genauigkeit:** An einer HVS 12,8 kWh mit 14 Tagen echter Daten, die Zähler absichtlich weggelassen: Verbrauch je
  Stunde im Mittel 0,03 kW neben dem mit Zählern, nachts 0,02 kW, höchstens 0,14 kW. Wechsel wie Netzladen-Beginn
  verschmieren über die Stunde davor und danach.

## „Reserve nachführen“: Hinweis auf eingerichteten Notstrom (Blueprint, Akku-Steuerung 0.48.4) · Paket 1.62.4
Nach dem Update: Seite neu laden. **Blueprints aktualisieren** ist freiwillig: Geändert haben sich nur die Beschreibung,
der Hilfetext des Felds „Reserve“ und eine Frage in der Meldung „Akku entlädt trotz Reserve“, das Verhalten ist gleich.

- **Notstrom vermutlich nötig:** An einer Anlage ohne eingerichteten Notstrom hielt ein Fronius GEN24 die
  Notstromreserve nicht, der Akku entlud darunter. Beobachtet an einer Anlage, nicht belegt. Die Fronius-Anleitung nennt
  „Notstrom eingerichtet (PV Point oder Full Backup)“ jetzt auch bei Reserve nachführen und Entlade-Bremse, nicht nur bei
  Laden & Halten. In „Wenn etwas nicht klappt“ ist es die erste Prüfung bei „Reserve hat nicht gehalten“, und die
  Meldung fragt danach (DE/EN).

## Karten erkennen 2.0 auch unter dem neuen Namen „BYD HVS/HVM Manager“ (Akku-Steuerung 0.48.3, Akku-Zellen 0.51.3, Akku-Bilanz 0.6.1, Daten-Import 0.3.5) · Paket 1.62.3
Nach dem Update: Seite neu laden. Keine Blueprints, keine Helfer, kein Neustart. Wer 2.0 nicht benutzt, merkt nichts.

- **2.0 heißt jetzt „BYD HVS/HVM Manager“** (Domain `byd_hvs_manager`, vorher „Fronius Battery Manager“,
  `fronius_battery_manager`). Akku-Steuerung, Akku-Zellen, Akku-Bilanz und Daten-Import erkennen 2.0 unter beiden Namen:
  Tagesarchiv, BMS-Log, Abfrageintervall, nutzbare Kapazität, letzte Kalibrierung, die Meldungen je Funktion und „unter 2.0
  nicht gebraucht“. Die Vorabversionen bis 2.0.0b10 mit dem alten Namen werden weiter erkannt.
- Die Hinweise der Akku-Steuerung und des Knopfs „Paket“ sowie README und Anleitungen nennen 2.0 mit dem neuen Namen
  (12 Sprachen).

## „Reserve nachführen“: Warnung für Sungrow, SMA und GoodWe; richtige Akku-Zähler für fronius_modbus (Blueprint, Akku-Steuerung 0.48.2, Begleit-Integration 1.5.1) · Paket 1.62.2
Nach dem Update: Seite neu laden. Sonst ist nichts nötig. Die Karte zeigt „Reserve nachführen“ als älter als das Paket;
**Blueprints aktualisieren** ist freiwillig, denn geändert hat sich nur die Beschreibung, das Verhalten ist gleich.
Begleit-Integration 1.5.1 ändert nur einen Text im Einstellungsdialog (Update mit Neustart, wann es passt).

- **Reserve nachführen – Warnung für andere Wechselrichter:** Bei Sungrow, SMA und GoodWe nicht auf „Aktiv“ stellen. Ein
  Sungrow lädt laut Hersteller aus dem Netz nach, sobald der Ladestand unter der Reserve liegt, und die Automation hält
  die Reserve absichtlich bis gut 1 Punkt über dem Ladestand. SMA und GoodWe speichern Mindest-Ladestand und Reserve im
  Flash und sehen sie nicht zum laufenden Schreiben vor. Das steht jetzt in der Beschreibung des Blueprints, im README
  und in den Anleitungen. Es stammt aus Herstellerunterlagen und Nutzerberichten; an keinem dieser Geräte geprüft.
- **Akku-Zähler fürs Tagesarchiv:** Die Anleitungen nannten nur die Sensoren der Integration „SunSpec“, die sie nirgends
  einrichten lassen. Mit fronius_modbus heißen die Zähler „Speicher-Ladeenergie gesamt“ und „Speicher-Entladeenergie
  gesamt“; den Kanal wählt fronius_modbus laut Quellcode je Gerät selbst. An einer Anlage verglichen, sind beide Paare
  Stunde für Stunde gleich. Wer die SunSpec-Sensoren eingetragen hat, muss nichts ändern. Der Einstellungsdialog der
  Begleit-Integration nennt ab 1.5.1 beide.
- **Welcher Wechselrichter:** Der Schnellstart sagt jetzt, dass Stufe 1 und 2 mit jedem Wechselrichter gehen (am Code
  geprüft, mit anderen als Fronius nie getestet). Der Verto Plus steht als „ungeprüft“ in den Anleitungen. Der Satz, die
  eingebaute Integration „Fronius“ könne nicht steuern, ist überholt: Sie reicht für dieses Paket nicht, weil ihr u. a.
  Notstromreserve und Einspeise-Regelung fehlen.

## „Reserve nachführen“ hält auch, wenn der Akku knapp über dem Startwert liegt (Blueprint, Akku-Steuerung 0.48.1) · Paket 1.62.1
Nach dem Update: Seite neu laden. Nur wer „Reserve nachführen“ benutzt: **Blueprints aktualisieren** (Akku-Steuerung →
„Blueprints älter als das Paket“). Keine Helfer, kein Neustart.

- **Behoben – Reserve wurde nie angehoben:** Die Automation hebt die Reserve erst nach 10 bis 15 Minuten Bestätigung an. Fiel der Akku in
  dieser Zeit unter den Startwert, hob sie die Reserve gar nicht mehr an, und er entlud bis zur alten Reserve. Dasselbe geschah, wenn
  man den Startwert im Betrieb über den Ladestand stellte, z. B. von 15 auf 40 % bei 33 %. Die Karte zeigte dabei weiter „bereit“, und
  die Warnung aus 1.62.0 kam nicht.
- **Jetzt** hält die Automation in beiden Fällen beim Ladestand, den der Akku nach der Bestätigung hat. Hängt eine Anlage gerade in diesem
  Zustand, hebt sie die Reserve 10 bis 15 Minuten nach „Blueprints aktualisieren“ an.
- **Unverändert:** Was die Sonne beim Halten unter dem Startwert lädt, darf das Haus wieder verbrauchen. Angehoben wird nie über den
  Ladestand.
- **Nimmt der Wechselrichter die Reserve nicht an,** versucht es die Automation jetzt auch unter dem Startwert alle 5 Minuten weiter.
- **Reserve von Hand gesenkt:** Beim Halten bleibt sie wie bisher so. Fällt der Akku gerade erst unter den Startwert, hebt die Automation
  sie nach der Bestätigung wieder an; über dem Startwert war das schon immer so.
- **Behoben – Überschrift widersprach der Warnung:** Ohne Sensor für die Akku-Leistung stand auf der Seite „Steuerung“ „Der Akku entlädt
  nicht weiter“ über „Reserve hat nicht gehalten“. Jetzt steht dort „Der Wechselrichter regelt selbst“.
- Die Frage nach dem Ladestand-Sensor in der Warnung ist klarer formuliert (12 Sprachen).
- **Anleitung berichtigt:** Ohne Entladen sinkt der Ladestand einer HVS um rund 3 Punkte am Tag, nicht um „0,6–3“. Von 40 auf 5 % sind das
  rund 12 Tage statt „2 bis 6 Wochen“. Die Karte hat immer mit dem gemessenen Wert gerechnet. Für den HVM gibt es nur einen Wert aus dem
  Forum.
- **Stand der Prüfung:** Im Rechenmodell (Akku mit 12,8 kWh) hält es in allen 570 Fällen mit 200 bis 6000 W. Im
  Wegwerf-Home-Assistant (2026.12.0 und 2024.11.3) trat der Fehler mit dem Blueprint aus 1.62.0 auf und mit dem neuen nicht, auch mit
  Neustart und Wechsel mitten im Hängen. Von den 24 bisherigen Rechenfällen ändert sich nur der mit dem nicht
  angenommenen Wert. An einer echten Anlage nicht geprüft.

## „Reserve nachführen“ warnt, wenn der Akku trotz Reserve weiter entlädt (Blueprint, Akku-Steuerung 0.48.0) · Paket 1.62.0
Nach dem Update: Seite neu laden. Nur wer „Reserve nachführen“ benutzt: **Blueprints aktualisieren** (Akku-Steuerung →
„Blueprints älter als das Paket“). Keine Helfer, kein Neustart.

- **Neu – Warnung „Reserve hat nicht gehalten“:** Entlud der Akku auf Stufe „Aktiv“ trotz Reserve weiter, senkte die Automation die
  Reserve bis zur Untergrenze mit, und die Karte zeigte dabei „hält bei …“. Jetzt kommt eine Meldung in der Seitenleiste, dazu ein
  Eintrag im Logbuch, und die Karte zeigt es 24 Stunden lang: in der Statuszeile, im Chip und oben auf der Seite „Steuerung“.
- **Wann sie kommt:** Der Ladestand sinkt unter der Reserve um mindestens 2 Punkte in höchstens 2 Stunden und danach um mindestens einen
  weiteren Punkt in höchstens einer Stunde. Durch den Eigenverbrauch des BMS allein (rund 3 Punkte am Tag) geht das nicht. Beim selben
  Halten höchstens alle 24 Stunden. Entlädt der Akku langsamer als etwa 1 Punkt je Stunde, kommt keine Warnung.
- **Was sich nicht ändert:** Die Automation warnt nur und senkt die Reserve weiter mit. Bliebe sie stehen, könnte der Wechselrichter bis
  dorthin aus dem Netz nachladen. Warum ein Wechselrichter die Reserve nicht hält, ist nicht belegt.
- **Neue Eingabe** „Meldung, wenn der Akku trotz Reserve entlädt“, z. B. für eine Nachricht aufs Handy. Ohne Änderung erscheint sie in
  der Seitenleiste.
- **Anleitung:** Die Fehlerbehebung sagt, wie man im Verlauf erkennt, ob der Wechselrichter die Reserve nicht hält oder ob in der
  Automation ein anderer Ladestand-Sensor steht.
- **Stand der Prüfung:** im Wegwerf-Home-Assistant mit erfundenem Ladestand (2026.12.0 und 2024.11.3, deutsch und englisch), auch mit
  Neustart und Wechsel vom alten Blueprint mitten im Halten. Im Rechenmodell (Akku mit 12,8 kWh) meldet sie bei 300 bis 1200 W 10 bis
  65 Minuten, nachdem die Reserve zum ersten Mal gesenkt wurde; bei Sonne unter dem Startwert, Pausen und Korrekturen des BMS kommt
  nichts. An den Aufzeichnungen einer HVS (zehn Monate)
  nachgerechnet kein Fehlalarm. An einer echten Anlage ist die Warnung noch nicht vorgekommen.

## „Rückstand je Modul“ sagt jetzt, warum er nicht lernt (Akku-Zellen 0.51.2, Begleit-Integration 1.4.1) · Paket 1.61.6
Nach dem Update: Seite neu laden. Für den Hinweis zusätzlich die Begleit-Integration auf 1.4.1 aktualisieren und Home Assistant
neu starten. Keine Helfer, keine Blueprints. Betrifft nur, wer den experimentellen Sensor „Rückstand je Modul“ eingeschaltet hat.

- **Behoben – „lernt 0/100“ ohne Grund:** Der Sensor lernt nur, wenn zwei Abfragen höchstens 25 Sekunden auseinanderliegen.
  Die Anleitung empfiehlt aber 30 bis 60 Sekunden, und dann blieb er für immer bei „lernt 0/100“.
- **Jetzt** steht im Modulkasten „Abfrage zu selten“. Der Tooltip und das Modul-Fenster nennen den gemessenen Abstand und die
  Abhilfe: „⏱ Abfrage“ unten in der Karte auf **20 s** stellen (nur Admins). Das Intervall in den Optionen von byd_hvs reicht
  dafür nicht.
- **Auslesen zu lang:** Steht die Abfrage schon auf 20 s oder weniger und die Werte kommen trotzdem zu selten, sagt die Karte
  das. Nach der Rechnung trifft das 2 oder 3 Türme HVS mit je 5 Modulen; dort kann der Sensor nicht lernen.
- **Anleitung berichtigt:** Sie nennt die 20 s jetzt überall, wo es um den Sensor geht, und hat eine Tabelle, welcher Akku
  schnell genug auszulesen ist. Für alles andere bleibt es bei 30 bis 60 s.
- **Neu am Sensor:** die Attribute `abfrage_abstand_s` (je Turm) und `abfrage_abstand_max_s`. An der Rechnung ändert sich
  nichts, Gelerntes bleibt erhalten.
- **Stand der Prüfung:** im Wegwerf-Home-Assistant mit erfundenen Akku-Daten. Alle 30 s abgefragt: kein einziger Stromsprung, und der
  Sensor nennt 30 s (2026.12.0 und 2024.11.3). Alle 20 s: 203 Sprünge in vier Tagen, fertig gelernt (2026.12.0). Die Karte
  auf der Testseite in 12 Sprachen und am Handy; mit der Begleit-Integration bis 1.4.0 zeigt sie dasselbe wie 0.51.1. Das
  Auslesen ist nur an einem Turm mit 160 Zellen gemessen, die Werte für mehrere Türme sind gerechnet. Auf den
  Aufzeichnungen einer HVS (20 s, 11 Tage) nachgerechnet kam nie ein falscher Hinweis. In einer echten Anlage mit 20 s läuft es
  ohne Auffälligkeit; der Hinweis selbst kam dort nicht vor.

## „Entladen“ von Hand endet nicht mehr von selbst, wenn ein Halten vorbei ist (Blueprints, Akku-Steuerung 0.47.5) · Paket 1.61.5
Nach dem Update: Seite neu laden. Nur wer „Modul nachrüsten“, Ausgleichs-Halten oder Winter-Schonung benutzt: **Blueprints
aktualisieren** (Akku-Steuerung → „Blueprints älter als das Paket“), am besten nicht, während geladen, entladen oder gehalten
wird. Keine Helfer, kein Neustart.

- **Behoben – „Entladen“ brach nach kurzer Zeit ab:** Wer gleich nach „Modul nachrüsten“ oder der Winter-Schonung „Entladen“
  wählte oder damit das Ausgleichs-Halten abbrach, bekam kurz darauf das alte Ziel zurück, z. B. 80 %. Lag der Ladestand
  darunter, endete das Entladen in diesem Moment.
- **Jetzt** entlädt der Akku bis zum Ziel, das beim Start da stand. Erst danach kommt das alte Ziel zurück: bei „Modul
  nachrüsten“ nach 15 Sekunden, beim Ausgleichs-Halten nach ein bis zwei Minuten, bei der Winter-Schonung im 5-Minuten-Takt.
- **Nebenwirkung:** Beim Ausgleichs-Halten geht auch die Stufe erst dann auf „Nur beobachten“ zurück. Hast du das Ziel beim
  Entladen selbst geändert, räumen Ausgleichs-Halten und Winter-Schonung gleich auf und lassen dein Ziel stehen; nach „Modul
  nachrüsten“ wird es am Ende durch das alte ersetzt.
- **Anleitung berichtigt:** „Entladen“ beendet Laden & Halten nicht, wenn es über die Notstromreserve hält. Der Akku entlädt
  dann bis zum Ziel, und es hält dort weiter. Das war schon bisher so.
- **Stand der Prüfung:** im Wegwerf-Home-Assistant mit nachgebautem Wechselrichter. Mit den Blueprints aus 1.61.4 stand in
  allen drei Fällen nach höchstens sechs Minuten das alte Ziel da, und das Entladen war vorbei (2026.12.0). Mit den neuen
  läuft es bis zum Ziel, danach steht das Ziel wieder auf 80 % (2026.12.0 und 2024.11.3), bei „Modul nachrüsten“ und
  Ausgleichs-Halten auch nach einem Neustart beim Entladen. Auf beiden auch: „Entladen“ mitten im Halten, Ziel beim Entladen
  selbst geändert (Ausgleichs-Halten), „Entladen“ in einem Zeitfenster und die Fälle aus 1.61.3 und 1.61.4. Englische
  Blueprints nur auf 2026.12.0. An einer echten Anlage nicht geprüft.

## Ladesperre („Modul nachrüsten“) nimmt dem Vollladen nicht mehr das Ziel weg (Blueprint, Akku-Steuerung 0.47.4) · Paket 1.61.4
Nach dem Update: Seite neu laden. Nur wer „Modul nachrüsten“ benutzt: **Blueprints aktualisieren** (Akku-Steuerung →
„Blueprints älter als das Paket“), am besten nicht, während geladen oder gehalten wird. Keine Helfer, kein Neustart.

- **Behoben – Vollladen hörte zu früh auf:** Endete das Halten aus „Modul nachrüsten“ auf die Minute genau zur Prüfzeit des
  Vollladens (Standard 01:00) und war es fällig, stellte die Ladesperre 15 Sekunden später das alte Ziel zurück, mitten im
  Laden. Das Vollladen endete dann beim alten Ziel, z. B. 80 %, und der nächste Versuch kam erst Tage später.
- **Jetzt:** Die Sperre wird wie bisher sofort gelöst. Das alte Ziel kommt erst zurück, wenn nicht mehr aus dem Netz geladen
  wird: 15 Sekunden danach, nach einem sehr kurzen Laden (unter gut einer Minute) erst im 5-Minuten-Takt. Die Meldung am
  Ende sagt das dazu, das Zurückstellen steht im Logbuch. Ohne Laden aus dem Netz ändert sich nichts.
- **Nebenwirkung:** Wählst du gleich nach dem Ende von Hand „Laden aus Netz“, lädt der Akku bis zum Ziel aus „Modul
  nachrüsten“; das alte Ziel steht erst danach wieder da. Ein Ziel, das du während dieses Ladens von Hand änderst, wird am
  Ende durch das alte ersetzt.
- **Stand der Prüfung:** im Wegwerf-Home-Assistant mit nachgebautem Wechselrichter und dem echten Vollladen. Mit dem
  Blueprint aus 1.61.3 stand das Ziel 35 Sekunden nach dem Ende wieder auf 80 %, und bei 85 % war das Laden schon vorbei
  (2026.12.0). Mit dem neuen lädt es bis 100 %, danach steht das Ziel wieder auf 80 % (2026.12.0 und 2024.11.3), auch nach
  einem Neustart beim Laden. Auf beiden auch: von Hand beendet, danach von Hand „Entladen“ oder „Laden aus Netz“ (auch
  sehr kurz), Ende ohne Vollladen. Nur auf 2026.12.0: Start innerhalb eines Zeitfensters (Durchgang nachgestellt),
  englischer Blueprint. An einer echten Anlage nicht geprüft.

## Winter-Schonung und Ausgleichs-Halten lassen nach dem Vollladen kein falsches Ziel stehen (Blueprints, Akku-Steuerung 0.47.3) · Paket 1.61.3
Nach dem Update: Seite neu laden. Nur wer Winter-Schonung oder Ausgleichs-Halten benutzt: **Blueprints aktualisieren**
(Akku-Steuerung → „Blueprints älter als das Paket“), am besten nicht, während geladen oder gehalten wird. Keine Helfer, kein
Neustart.

- **Behoben – falsches Ziel nach dem Vollladen:** Endete das Halten auf die Minute genau zur Prüfzeit des Vollladens und war
  es fällig, lud es zwar voll. Danach blieb aber das Ziel des Haltens stehen, z. B. 10 % (Winter-Schonung) oder 70 %
  (Ausgleichs-Halten) statt der eingestellten 80 %. Das ist dieselbe Ursache wie beim Zeitplan in 1.61.2 und kommt selten
  vor: beim Ausgleichs-Halten nur, wenn „Halten bis“ gleich der Prüfzeit ist (Standard 12:00 und 01:00).
- **Jetzt:** Beide stellen das alte Ziel erst zurück, wenn nicht mehr aus dem Netz geladen wird und sich der Akku-Modus seit
  30 Sekunden nicht geändert hat. Ohne Vollladen ändert sich am Ablauf nichts.
- **Nebenwirkung:** Wählst du gleich nach dem Ende von Hand „Laden aus Netz“, lädt der Akku bis zum Ziel des Haltens; das alte
  Ziel steht erst danach wieder da. Beim Ausgleichs-Halten geht auch die Stufe erst dann auf „Nur beobachten“ zurück.
- **Stand der Prüfung:** im Wegwerf-Home-Assistant mit nachgebautem Wechselrichter und dem echten Vollladen. Mit den
  Blueprints aus 1.61.2 blieb das Ziel danach auf 10 bzw. 70 % stehen (2026.12.0), mit den neuen steht es wieder auf 80 %
  (2026.12.0 und 2024.11.3), auch ohne Vollladen und nach einem Neustart beim Laden. Nur auf 2026.12.0: Update mitten in
  einem Durchgang, englische Blueprints. Der laufende Durchgang wurde dabei nachgestellt, nicht über Stunden abgewartet; der
  ganze Ablauf lief in der Simulation. An einer echten Anlage nicht geprüft.

## Zeitplan nimmt dem Vollladen nicht mehr das Ziel weg (Blueprint, Akku-Steuerung 0.47.2) · Paket 1.61.2
Nach dem Update: Seite neu laden. Nur wer den Zeitplan benutzt: **Blueprints aktualisieren** (Akku-Steuerung → „Blueprints
älter als das Paket“), am besten nicht, während geladen oder gehalten wird. Keine Helfer, kein Neustart.

- **Behoben – Vollladen hörte zu früh auf:** Endete ein Zeitfenster auf die Minute genau zur Prüfzeit des Vollladens
  (Standard 01:00), ohne dass das Ziel erreicht war, begann das Vollladen – und der Zeitplan stellte eine Minute später
  „sein“ Ziel zurück. Bei einem Zeitfenster bis 100 % endete das Vollladen dann schon beim alten Ziel, z. B. 80 %, und der
  nächste Versuch kam erst Tage später. Bei einem anderen Ziel, z. B. 90 %, lud es zwar voll, danach blieb das Ziel aber
  auf 90 statt 80 %.
- **Jetzt:** Der Zeitplan stellt das alte Ziel erst zurück, wenn der Akku-Modus seit 30 Sekunden wieder „Automatik“ ist.
  Ohne Vollladen ändert sich am Ablauf nichts. Beginnt während des Vollladens das nächste Zeitfenster, setzt es aus wie
  bisher.
- **Nebenwirkung:** Wählst du gleich nach einem Zeitfenster von Hand „Laden aus Netz“ oder „Entladen“, steht das alte Ziel
  erst danach wieder da, nicht schon nach einer Minute.
- **Stand der Prüfung:** im Wegwerf-Home-Assistant 2026.12.0 und 2024.11.3 mit nachgebautem Wechselrichter: mit dem Blueprint aus
  1.61.1 beide Fehler nachgestellt, mit dem neuen lädt es bis 100 % und das Ziel steht danach wieder auf 80 %. Dazu: nächstes
  Zeitfenster während des Vollladens, direkt anschließendes Zeitfenster ohne Vollladen, Zeitplan zwischendurch
  ausgeschaltet, Neustart beim Laden, englischer Blueprint. An einer echten Anlage nicht geprüft.

## Fahrplan: Hinweis statt flacher Kurve, wenn die Akku-Zähler fehlen (Akku-Steuerung 0.47.1) · Paket 1.61.1
Nach dem Update: Seite neu laden. Keine Blueprints, keine Helfer, kein Neustart. Wer den Akku mit beiden Zählern in den
Energie-Einstellungen hat, sieht keinen Unterschied.

- **Behoben – Prognose mit „kein Verbrauch“:** Die Karte lernt den Verbrauch je Uhrzeit aus den Zählern der
  Energie-Einstellungen. Fehlte dort die Entladung des Akkus, galten genau die Stunden, in denen er das Haus versorgt, als
  „kein Verbrauch“: Die Kurve blieb abends flach, „reicht bis“ wurde zu lang. Stunden, in denen der Ladestand fällt, die
  Statistik aber keine Entladung zeigt, zählen jetzt nicht mehr mit.
- **Neu – Hinweis unter der Kurve:** Fehlt die Entladung an mindestens der Hälfte der letzten 14 Tage, steht dort „Keine Prognose“
  mit der Bitte, die beiden Akku-Zähler zu prüfen (fehlen, ohne Werte oder vertauscht). „Demnächst“ bleibt, „reicht bis“
  rechnet dann mit dem Verbrauch von jetzt. 12 Sprachen.
  Grobe Zähler (Schritte bis 1 kWh) lösen den Hinweis nicht aus.
- **Nicht dabei:** Fehlt nur der Zähler für die Ladung, zählt das Laden aus dem Netz weiter als Verbrauch.

## Fahrplan rechnet Zeitplan und fälliges Vollladen mit (Akku-Steuerung 0.47.0, Akku-Zellen 0.51.1) · Paket 1.61.0
Nach dem Update: Seite neu laden. Keine Blueprints, keine Helfer, kein Neustart. Nur die Anzeige – an der Steuerung
ändert sich nichts.

- **Behoben – Fahrplan überging den Zeitplan:** Die Prognose unter „Ansehen“ fiel z. B. um 12 Uhr auf die Reserve, obwohl
  darunter stand, dass der Zeitplan um 12 Uhr lädt. Steht der Zeitplan auf „Aktiv“, rechnet die Kurve seine Zeitfenster
  der nächsten 24 Stunden jetzt mit: laden bis zum Ziel (mit eingestellter Leistung und Höchstdauer), halten, danach
  weiter nach Verbrauch und Sonne. Das gilt auch für die Vergleichskurve und den Plan unter „Laden & Halten planen“.
- **Zeitfenster sichtbar:** Sie sind in der Kurve hinterlegt, und „Demnächst“ nennt jedes mit Ziel und Ende („Zeitplan
  lädt bis 80 % und hält bis 05:00“) statt nur den nächsten Start. Reicht die Zeit nicht, steht dort „bis etwa 56 % statt
  80 %“; setzt der Zeitplan voraussichtlich aus, der Grund (z. B. Vollladen ist fällig, Laden & Halten läuft schon). 12 Sprachen.
- **Genauer beim Halten:** Über die Notstromreserve hält ein GEN24 höchstens 95 % – die Kurve fällt nach dem Laden auf
  100 % jetzt bis dahin, statt bei 100 % zu bleiben. Beim Halten über die Entladesperre bleibt der Ladestand stehen.
- **Fälliges Vollladen in der Kurve:** Steht das Vollladen auf „Aktiv“ und ist es in den nächsten 24 Stunden fällig, lädt
  die Kurve ab der Prüfzeit auf 100 % (mit eingestellter Leistung und Höchstdauer) – auch ohne Zeitplan. Beginnt währenddessen
  ein Zeitfenster, steht unter „Demnächst“, dass der Zeitplan aussetzt. Macht die Sonne den Akku vorher voll, entfällt es.
- **„Demnächst“ nennt beim Vollladen den richtigen Tag:** War der letzte Versuch erst vor Kurzem oder läuft zur Prüfzeit
  Laden & Halten, steht dort der Tag, an dem es wirklich startet. Wird der Akku laut Prognose vorher voll, steht das dabei.
- **Behoben – „Dauerverlust: lernt, Tag 21/21“ blieb stehen** (Akku-Zellen, Modul-Fenster): Nach 21 Tagen steht dort jetzt,
  was noch fehlt – „lernt, 3/5 Messungen“ oder „noch unklar“. Gerechnet wird wie bisher. 12 Sprachen.
- **Nicht dabei:** Ein Ausgleichs-Halten nach dem Vollladen – die Kurve geht danach gleich auf „Automatik“. Die Anzeige
  „reicht bis“ für die Nacht kennt den Zeitplan noch nicht.

## Dauerverlust je Modul im Modul-Fenster (Akku-Zellen 0.51.0) · Paket 1.60.0
Nach dem Update: Seite neu laden. Keine Blueprints, keine Helfer. Braucht die Begleit-Integration ab 1.4.0 und den
aktivierten Sensor „Rückstand je Modul (experimentell)“ – sonst bleibt alles wie bisher.

- **Kachel „Rückstand“ zeigt den Dauerverlust:** Verliert ein Modul jeden Tag etwas mehr Ladung als die übrigen, lernt
  die Begleit-Integration das aus ihren Messungen und rechnet es mit ein. Im Modul-Fenster steht dann z. B.
  „Dauerverlust 35 mAh/Tag“ oder „kein Dauerverlust“, vorher „lernt, Tag 6/21“; der Tooltip (am Handy ⓘ) nennt
  Unsicherheit und Zahl der Messungen. Es braucht mindestens 5 Messungen über 21 Tage und ein klares Ergebnis. 12 Sprachen.

## Akku-Zellen: Tiefstwert / jetzt / Höchstwert einzeln schaltbar (Akku-Zellen 0.50.0) · Paket 1.59.0
Nach dem Update: Seite neu laden. Keine Blueprints, keine Helfer, kein Neustart.

- **Min/Max je Zelle feiner ansehen:** Die Felder Tiefstwert, jetzt und Höchstwert unter den Balken (Karte und
  Modul-Fenster) sind jetzt Knöpfe – antippen blendet den Wert aus oder ein, einer bleibt immer an; jedes Gerät merkt sich
  die Wahl. Ein Wert allein: der Balken zeigt genau diesen (im Modul-Fenster auch die Zahl darüber), nur „jetzt“ ist die
  normale Ansicht mit Min/Max im Tooltip. Tiefst- und Höchstwert zusammen: der Balken schwebt vom Tiefst- zum Höchstwert,
  ein Strich zeigt den jetzigen Wert. Tiefstwert + jetzt bzw. jetzt + Höchstwert: gestapelt ohne den fehlenden Teil.
  Alle drei an: wie bisher.
- **„Skala: Auto“ zoomt auf die eingeschalteten Werte** – mit nur Tiefstwert werden wenige mV Unterschied sichtbar; liegt
  der Median außerhalb, fehlt seine Linie. Feste Skalen bleiben fest. Beim Abspielen gelten Tiefst- und Höchstwert für
  den ganzen Tag.

## Akku-Steuerung nimmt unter 2.0 die Helfer, die 2.0 liest; Kapazität brutto und SOC vor/nach Korrektur (Akku-Steuerung 0.46.0, Akku-Zellen 0.49.0) · Paket 1.58.0
Nach dem Update: Seite neu laden. Keine Blueprints, keine Helfer, kein Neustart. Ohne die Integration Fronius Battery
Manager (2.0) ändert sich in der Akku-Steuerung nichts.

Akku-Zellen, „Verlauf & Bericht“ → Kapazität und Kachel „rein / raus“ (Fragen aus dem Forum):

- **kWh netto und brutto:** Die Tabelle der Messungen zeigt neben netto (ohne Gegenrichtung) jetzt auch **brutto** = alles
  ab Lade- bzw. Entladebeginn (netto + Gegenrichtung; letzte Spalte, „der Nennkapazität“ bezieht sich weiter auf netto). Das passt zu „rein“ bzw. „raus“ der Zähler über dieselbe Zeit.
- **SOC-Spalte klarer:** „SOC laut BMS“ heißt jetzt **„SOC-Anzeige (vor Korrektur)“** – „7 → 100 %“ ist der Ladestand, den das
  BMS beim Erkennen von leer bzw. voll zeigte, nicht „von 7 % geladen“. Kennt das BMS-Log den Sprung an diesem Ende, steht
  darunter **„korrigiert 1 → 100 %“** (darauf setzte das BMS gleich danach).
- **Kachel mit denselben Zählern wie die Kapazität:** Ohne Akku in den Energie-Einstellungen (und ohne `battery:`) nimmt die
  Kachel „rein / raus“ (und „Wirkungsgrad“, „Akku-Info“, Tageswert, „Zyklen“) die Akku-Zähler aus den Optionen der Begleit-Integration
  („Akku geladen/entladen – Energiezähler“) statt der BMU – dieselben, mit denen die Kapazität rechnet. Sie gelten ab dem
  ersten Nachtlauf des Archivs mit dieser Option. Rechnen Kachel und Kapazität trotzdem mit verschiedenen Zählern (z. B.
  andere Zähler in den Energie-Einstellungen), sagt es die Zusammenfassung der Kapazität.

Akku-Steuerung:

- **Helfer aus 2.0:** 2.0 liest die Helfer über Rollen; Vorgabe sind die Helfer dieses Pakets. Weicht eine Rolle ab
  (z. B. ein eigener Helfer für die Ladeleistung), meldet 2.0 das der Karte, und die Akku-Steuerung zeigt und setzt genau
  diesen Helfer – bei allen Funktionen, auch gegen die Angaben in der Kartenkonfiguration (nur `false` = Funktion aus
  bleibt). Das gilt für die Helfer und die tiefste/höchste Zellspannung; eigene Angaben für andere Sensoren (Ladestand,
  Zelle Nr., letzte Kalibrierung) bleiben, den Ladestand sucht die Karte weiter selbst. Bisher schrieb die Karte dann den Vorgabe-Helfer, den 2.0 nicht liest. „Helfer anlegen“ bietet ersetzte
  Vorgabe-Helfer nicht mehr an. Ältere Fassungen von 2.0 melden das nicht – dann gilt die Kartenkonfiguration wie bisher.
- **Neuer Hinweis „2.0 liest hier mehrere Helfer“:** Zeigen in 2.0 mehrere Rollen mit derselben Vorgabe auf verschiedene
  Helfer (z. B. die Stufe von „Sanftes Netzladen“ bei Vollladen und Netzladen sanft), nimmt die Karte die Vorgabe und
  nennt sie; gleich stellen in 2.0 unter Konfigurieren.
- **Sensoren unter 2.0:** Tiefste und höchste Zellspannung sucht die Karte über die Sensoren von 2.0, wenn es die üblichen
  IDs nicht gibt; die letzte Kalibrierung zuerst dort (2.0 legt sie unter einer anderen ID an).
- Die Meldung von 2.0 gibt es nur für Admins. Für andere Benutzer gilt die Kartenkonfiguration; ab Werk ist die Karte für
  sie nur lesend (`admin_only`).

## Akku-Bilanz und Akku-Steuerung finden die Sensoren von byd_hvs auch unter anderer ID (Akku-Bilanz 0.6.0, Akku-Steuerung 0.45.0, Akku-Zellen 0.48.0) · Paket 1.57.0
Nach dem Update: Seite neu laden. Keine Blueprints, keine Helfer, kein Neustart.

- **Wie Akku-Zellen seit 1.56.0:** Heißen die Sensoren von byd_hvs anders als `sensor.byd_…` (z. B.
  `sensor.byd_battery_…_byd_state_of_charge` oder mit `_2` am Ende, so legen manche Fassungen von byd_hvs bzw. Home
  Assistant sie an), findet jetzt auch **Akku-Bilanz** Ladestand, Gesundheit, BMU-Zähler, Typ, Module und Türme und
  **Akku-Steuerung** Ladestand, Gesundheit, Typ, Module und Türme (Akkugröße für „voll um …“, „reicht bis“, Fahrplan).
  Eigene Angaben gelten weiter (`soc:` / `soh:` in Akku-Bilanz, `soc_entity:` / `soh_entity:` in Akku-Steuerung); steht
  dort genau die Vorgabe, sucht die Karte trotzdem. Fehlt `soc_entity` in Akku-Steuerung ganz, zeigt sie jetzt den Ladestand
  von byd_hvs (vorher blieb die Anzeige leer).
- **Hinweis für Admins**, wenn byd_hvs Werte liefert, der Ladestand aber fehlt – mit dem Grund: ausgeschaltet (einschalten
  unter byd_hvs → Entitäten), unter der erwarteten ID nicht da, oder die eigene Angabe liefert nichts. In Akku-Bilanz
  über der Auswertung, in Akku-Steuerung unter der Anzeige; im Fenster der Akku-Zellen-Karte nicht (dort steht er schon
  unter den Kacheln).
- **Einrichtung in Akku-Steuerung** (Automation anlegen) nimmt den gefundenen Ladestand-Sensor; die Vorschau zeigt seine
  ID ohne Seriennummer (gekürzt wie im Fenster „Paket“). Schon angelegte
  Automationen behalten ihre Eingabe „Ladestand“ – heißt der Sensor anders, dort von Hand ändern (Einstellungen →
  Automationen & Szenen).
- **Handbetrieb auch mit 2.0** (Akku-Steuerung): Meldet die Integration Fronius Battery Manager, welchen Helfer sie
  für den Handbetrieb liest, zeigt die Seite „Steuerung“ den Kasten „Handbetrieb“ auch dort und setzt genau diesen
  Helfer (ein eigener `manual_entity` gilt unter 2.0 nicht, `manual_entity: false` blendet ihn auch dort aus). Ältere Fassungen von 2.0 melden das nicht – dann bleibt der Kasten weg
  wie bisher. Die Meldung gibt es nur für Admins.
- Die drei Karten suchen mit demselben Baustein (eine Quelle statt Kopien). Die Entitäten-Registry lädt eine Seite
  höchstens einmal für alle Karten und nur, wenn ein Wert fehlt; mit den üblichen IDs gar nicht.
- Neu auf GitHub: Formulare für Fehlermeldungen und Wünsche (fragen Paket-, HA- und byd_hvs-Version und den Text aus
  „Für Fehlersuche kopieren“ ab).
- **Begleit-Integration im Marketplace-Katalog** (seit 14.12.2026): README und Anleitung/Guide nennen zuerst die Suche
  „BYD HVS/HVM Logger“ (Eintrag „… – Begleit-Integration“, Typ Integration); „Über Link hinzufügen“ bleibt als Ausweg.
- Neue Texte in allen 12 Sprachen; README (Akku-Bilanz) und Anleitung/Guide (Fehlersuche) ergänzt.

## Akku-Steuerung: Handbetrieb – die Automation stellt bis zu einer Uhrzeit nichts zurück (Akku-Steuerung 0.44.0, Blueprint Akku-Steuerung 1.56.0) · Paket 1.56.0
Nach dem Update: Seite neu laden, auf der Seite „Steuerung“ **„Helfer anlegen“** (neuer Helfer „Akku Handbetrieb bis“,
`input_datetime.akku_handbetrieb_bis`) und **„Blueprints aktualisieren“** (Akku-Steuerung). Wer die Helfer aus der
Datei (Helfer-Paket) hat: `fronius-gen24/akku_steuerung_helfer.yaml` neu kopieren und Home Assistant neu starten.
Sonst kein Neustart. Reihenfolge: erst „Blueprints aktualisieren“, dann den Handbetrieb benutzen – mit dem alten Blueprint
stellt die Automation weiter zurück (die Karte sperrt die Knöpfe, sobald sie den alten Blueprint erkennt).

- **Neu – Handbetrieb** (Seite „Steuerung“, für Admins, Kasten über „Alles zurücksetzen“): „1 h“, „4 h“, „Beenden“. Bis
  zur gewählten Uhrzeit stellt die Automation Akku-Steuerung bei ihrer Prüfung alle 5 Minuten den Speicher-Steuermodus
  und die Netz-Lade-/Entladeleistung **nicht** zurück – zum Probieren von Hand, z. B. direkt in fronius_modbus. Endet von
  selbst; danach korrigiert die nächste Prüfung wieder. Ins Logbuch schreibt sie höchstens alle 30 Minuten, was sie
  sonst zurückgestellt hätte. Ein Moduswechsel über die Karte, Ziel und Höchstdauer gelten weiter.
- **Andere Automationen laufen weiter** (Laden & Halten, Zeitplan, Bremsen, Lade-Grenze …): Der Kasten nennt, was gerade
  läuft oder auf „Aktiv“ steht. Oben in „Was gerade passiert“ (und in der klassischen Karte) steht „Handbetrieb bis
  16:00 – …“ mit „Beenden“, auch für Nicht-Admins (ohne Knopf).
- „Alles zurücksetzen“ beendet den Handbetrieb mit. Ist der Blueprint Akku-Steuerung in HA älter als 1.56.0, sagt der
  Kasten das und sperrt „1 h“ / „4 h“. Ohne den Helfer (oder mit `manual_entity: false`) und mit der Integration
  „Fronius Battery Manager“ (2.0) gibt es keinen Kasten.
- Blueprint: neue Eingabe „Handbetrieb bis (optional)“ (`manual_entity`, Vorgabe der neue Helfer); ohne den Helfer
  ändert sich nichts. Die Einrichtung in der Karte (Automation anlegen) trägt die Eingabe mit ein, braucht den Helfer
  aber nicht. Neue Texte in allen 12 Sprachen; README (Blueprints, Karte) und Anleitung/Guide ergänzt.

## Akku-Steuerung: Fahrplan auch ohne Sensor „Type“, Kopf-Text mit dem richtigen Ende (Akku-Steuerung 0.43.0, Akku-Zellen 0.47.0) · Paket 1.56.0
Nach dem Update: Seite neu laden. Keine Blueprints, keine Helfer, kein Neustart.

- **Behoben – Fahrplan zeigt kein Laden, „Plan starten“ trägt 0,5 h ein:** Die Akkugröße kam nur aus dem Sensor
  „Type“ von byd_hvs (× „Modules“ × „Towers“). Ist „Type“ ausgeschaltet, blieb die Kurve beim Laden aus dem Netz flach,
  „voll um …“ fehlte, und „Plan starten“ setzte die Höchstdauer auf 0,5 h – so geplantes Laden hörte nach 30 Minuten
  auf. Jetzt nimmt die Karte auch „Type (String)“ oder „Type from serial“, sonst die Zellzahl je Modul („ModuleCellCount“
  oder die Zellspannungen der Modul-Sensoren: 32 Zellen = HVS, 16 = HVM) und zählt ohne „Modules“ die Modul-Sensoren
  ab. Bleibt die Akkugröße unbekannt, steht es über der Kurve und in „Laden aus Netz“ / „Laden & Halten“ (mit
  Abhilfe), und „Plan starten“ trägt die größte Höchstdauer ein. Akku-Zellen nimmt für die Nennkapazität
  (Kapazität, Zyklen) denselben Weg.
- **Behoben – Kopf-Text nennt ein Ende nach „Halten bis“:** „Endet bei 100 % oder spätestens um 17:00 · danach halten
  bis 16:00“ – Laden & Halten beendet aber auch das Laden zur Halten-bis-Zeit. Liegt sie vor dem Ende aus der
  Höchstdauer, steht jetzt „spätestens um 16:00“ ohne „danach halten“.
- Neue Texte in allen 12 Sprachen; Anleitung/Guide (Fahrplan) ergänzt.

## Akku-Zellen: Kacheln finden die Sensoren von byd_hvs auch unter anderer ID, Zell-Rangliste im Zustandsbericht, „rein / raus“ je Zyklus (Akku-Zellen 0.44.0, 0.45.0, 0.46.0) · Paket 1.56.0
Nach dem Update: Seite neu laden. Keine Blueprints, keine Helfer, kein Neustart.

- **Behoben – Kacheln oben leer, obwohl die Zellen da sind** (GitHub-Issue #3): Die Karte las Ladestand, Leistung,
  Spannung, Temperatur und Gesundheit nur unter festen IDs (`sensor.byd_state_of_charge` …). Je nach Fassung von
  byd_hvs und Home Assistant heißen sie aber auch `sensor.byd_battery_…_byd_state_of_charge` oder `…_2`. Jetzt sucht
  die Karte unter den Sensoren von byd_hvs (Endung des Namens, sonst über die feste Kennung in der
  Entitäten-Registry) – auch für Akku-Info, Titel, Zähler und Tagesgrafik. Die Registry fragt sie nur, wenn ein Wert
  der Kacheln fehlt, und nur neu, wenn sich die Entitäten in Home Assistant ändern.
- **Neu – Hinweis unter den Kacheln (nur Admins):** „Keine Werte von byd_hvs für: …“ mit dem Grund – ausgeschaltet
  (bei byd_hvs unter Entitäten einschalten), unter `entities:` eingetragen, aber ohne Wert, oder nicht gefunden (dann
  unter `entities:` angeben, mit den Schlüsseln). Dazu ein Link zu byd_hvs und zur Anleitung.
- **Neu – Fenster „Paket“, Abschnitt „Sensoren von byd_hvs“:** je Sensor *gefunden*, *unter anderer ID gefunden*
  (ID gekürzt, ohne Seriennummer), *eigene Angabe (entities:)*, *ausgeschaltet*, *da, liefert nichts* oder *nicht
  gefunden*; fehlt ein Wert der Kacheln, wird die Zeile orange. Ist alles gefunden, ist der Abschnitt eine Zeile
  („✓ alle 16 gefunden“) zum Aufklappen. „Für Fehlersuche kopieren“ nimmt den Status mit,
  ohne Entitäts-IDs. Neue Texte in allen 12 Sprachen; Anleitung/Guide (Fehlersuche, Paket) und README ergänzt.
- **Nicht geändert:** Die Modul-Sensoren (`sensor.byd_tower_1_module_1` …) sucht die Karte weiter unter den festen
  IDs – heißen sie anders, `prefix:` oder `towers:` / `modules:` setzen.
- **Neu – Zustandsbericht, Zell-Rangliste** (Akku-Zellen 0.45.0): für alle Module je die drei Zellen, die am
  häufigsten die tiefste bzw. die höchste Spannung im Modul hatten, mit der Zahl der Tage (z. B. „M1.15 84×“) –
  beim tiefsten Ladestand des Tages, an denselben Tagen wie „Schwächste Zellen“ (Ladestand bis 10 %, sonst alle mit
  Hinweis). Gleichstand zählt für jede beteiligte Zelle; haben weitere Zellen so viele Tage wie die dritte, steht
  „+n weitere mit k×“ dahinter. Auch in „Als Text kopieren“; Köpfe und Werte erklären sich
  wie die übrigen Tabellen. Aus dem Tagesarchiv der Begleit-Integration, keine neue Integration nötig. 12 Sprachen,
  Anleitung/Guide ergänzt.
- **Behoben – Fenster „Paket“ unter 2.0** (Akku-Zellen 0.45.0, gilt auch für das Fenster in der Akku-Steuerung): Liegen
  nach dem Umzug auf 2.0 (Fronius Battery Manager) noch Blueprints von 1.x in Home Assistant, stand dort „Blueprints
  älter“ in Orange mit Punkt am Knopf, obwohl 2.0 sie nicht braucht. Jetzt steht die Zeile grau „unter 2.0 nicht
  gebraucht“ und zählt nicht mit.
- **Neu – „rein / raus“ je Zyklus** (Akku-Zellen 0.46.0): Ein Zyklus läuft von einem Tiefpunkt des Akkus bis zum
  nächsten; dazwischen muss mindestens ein Fünftel der Nennkapazität geladen und wieder entnommen worden sein. Eine
  Wolke am Nachmittag, kurzes Netzladen oder Stillstand zerteilen ihn darum nicht – anders als der Kalendertag, an dem
  ein Teil der Nacht immer am Vortag hängt. „Verlauf & Bericht“ hat dafür die fünfte Ansicht **Zyklen**: je Zyklus
  Anfang, Dauer, rein, raus, Wirkungsgrad, Ladestand am Anfang → Ende, Ende; dazu eine Zusammenfassung und der laufende
  Zyklus; Zeitraum 7–365 Tage. Wirkungsgrad nur bei höchstens 3 Punkten Unterschied im Ladestand (mit der
  Nennkapazität eingerechnet); „!“ bei Lücke in der Statistik, Zählersprung oder mehr raus als rein. Aus den
  Stundenwerten der Akku-Zähler wie „rein / raus“ – geht auch ohne Begleit-Integration. Die Kachel zeigt mit
  `energy_period: cycle` (Formular: „Weitere“) groß den letzten abgeschlossenen Zyklus und klein den laufenden;
  ohne die Angabe bleibt sie wie bisher beim Tag. Neue Texte in allen 12 Sprachen; Anleitung/Guide und README ergänzt.

## Akku-Zellen: Hinweis, wie eine Kapazitätsmessung zustande kommt (Akku-Zellen 0.43.1) · Paket 1.55.1
Nach dem Update: Seite neu laden. Keine Blueprints, keine Helfer, kein Neustart.

- **Neu – „Verlauf & Bericht“ → Kapazität:** Steht dort „Noch keine Messung im Zeitraum“, erklärt die Karte darunter
  den Weg dorthin: den Akku einmal ganz leer fahren – am besten mit kleinem, gleichmäßigem Strom (≈ 0,2 C, mit der
  Leistung für die eigene Nennkapazität) –, bis das BMS auf 1 % springt, und danach ohne Unterbrechung voll laden.
  Stoppt der Wechselrichter vorher an Mindest-Ladestand oder Notstromreserve, entsteht kein Leer-Punkt. Gilt auch im
  Zustandsbericht. Neue Texte in allen 12 Sprachen; Anleitung/Guide ergänzt.
- **Neu – Anleitung „Kapazität messen (Test von Hand)“** (Anleitung/Guide, unter „Verlauf & Bericht“): Schritt für
  Schritt mit Fronius GEN24 – voll laden, Automatiken für den Test auf „Nur beobachten“, mit einer Regel
  „Min. Entladeleistung“ im Wechselrichter bei ≈ 0,2 C bis leer entladen, Regel gleich löschen, sofort wieder voll
  laden, Stufen zurückstellen. Dazu, wann man es besser lässt (auffälliges Modul, Notstrom). Die Fronius-Anleitung
  nennt diese Regel als einzige Ausnahme zu „kein Zeitplan im Wechselrichter“. Einmal an einer Anlage mit zwei
  HVS-Türmen erprobt.
- **Geprüft – alte Akku-Zellen läuft trotz Update:** Ist eine ältere Akku-Zellen-Datei vor der Lade-Datei eingebunden
  (zweite Ressource), läuft die alte Fassung, und sie kennt den Knopf „Paket“ noch nicht. Die Akku-Steuerung zeigt
  dann „Paket“ mit orangem Punkt; das Fenster meldet Akku-Zellen als „mehrfach geladen … Ressourcen prüfen“. Kein
  neuer Code nötig, am Prüfstand nachgestellt.

## Akku-Zellen und Akku-Steuerung: Knopf „Paket“ für die Fehlersuche (Akku-Zellen 0.43.0, Akku-Steuerung 0.42.0) · Paket 1.55.0
Nach dem Update: Seite neu laden. Keine Blueprints, keine Helfer, kein Neustart.

- **Neu – Akku-Zellen:** Knopf **„Paket“** ganz rechts in der Leiste (in der Neo-Ansicht rechts neben „Steuerung“).
  Das Fenster zeigt alle Karten des Pakets und die Blueprints mit kurzem Inhalt, der Version, die der Browser
  ausführt, der Version auf dem Server und einem Status: aktuell, alt – Seite neu laden, nicht eingebunden oder
  mehrfach geladen. Darunter die Integrationen byd_hvs und die Begleit-Integration (Version, eingerichtet;
  „neuere Version verfügbar“ nur mit der Update-Anzeige des Marketplace) und die Umgebung: Home-Assistant-Version,
  Sprache, Browser oder App, Admin, wie die Karten geladen werden, Akku-Typ mit Türmen und Modulen. Die Version auf dem
  Server kommt aus der Lade-Datei des Pakets; bei einzeln eingebundenen Karten liest das Fenster den Kopf der Datei.
  Ob die Blueprints aktuell sind, sieht nur ein Admin.
- **„Für Fehlersuche kopieren“** legt alles als Text in die Zwischenablage – ohne Seriennummer, Adressen, Namen und
  Entitäts-IDs, darf so in Forum, PN oder GitHub. Daneben „Seite neu laden“.
- Ein **oranger Punkt** am Knopf erscheint nur, wenn etwas nicht passt: eine Karte doppelt geladen (zweite Ressource
  oder alte Datei – dann läuft die zuerst geladene Fassung, auch wenn eine neuere da ist), eine alte Fassung im
  Browser, eine fehlende Integration, ein Update der Integrationen (Marketplace) oder ältere Blueprints. Karten, die
  nicht eingebunden sind, zählen nicht. Was nur übers Netz geht, prüft das Fenster erst beim Öffnen.
- **Geändert – alle anderen Karten** (Akku-Bilanz 0.5.1, PV-Statistik 0.7.3, MPPT-Heatmap
  0.8.4, Sonnen-Vorschau 0.4.2, Reiter 0.3.1, PV-Auswertung Neo 0.11.1, Daten-Import 0.3.4, Dashboard „BYD Akku“
  0.4.1): Jede meldet beim Laden ihre Version, sonst ändert sich nichts. Karten von vor Paket 1.55.0 stehen im Fenster
  als „läuft, meldet keine Version“. In der Neo-Ansicht ist „Paket“ der letzte Knopf der Leiste.
- Option `paket: false` blendet den Knopf aus (auch im Formular).
- **Neu – Akku-Steuerung 0.42.0:** derselbe Knopf **„Paket“** oben rechts im Kopf, neben dem Modus (Seitenansicht: neben
  der Überschrift), mit demselben
  Fenster und denselben Prüfungen (Fenster und Texte kommen aus der Akku-Zellen-Karte; ohne sie kein Knopf). Wo die
  Steuerung eingebettet ist – Fenster „Steuerung“ in Akku-Zellen, Neo-Ansicht –, hat ihn nur die Leiste darüber.
  `paket: false` blendet ihn aus (im Formular unter „Weitere Einstellungen“).
- Doku: README (Option `paket`), Anleitung/Guide neuer Abschnitt „Paket“ mit Bild 41, Fehlersuche „Neue Funktion fehlt
  nach Update“ verweist auf den Knopf; Bilder 01, 03, 04, 07, 08, 09, 10, 21, 24, 33 und 38 mit dem neuen Knopf.

## Akku-Zellen: Zustandsbericht erklärt Begriffe und Zahlen (Akku-Zellen 0.42.0) · Paket 1.54.0
Nach dem Update: Seite neu laden und den Zustandsbericht neu herunterladen. Keine Blueprints, keine Helfer, kein Neustart.

- **Neu – Zustandsbericht:** Begriffe sind gepunktet unterstrichen – Zeilen- und Spaltenköpfe der Tabellen,
  Bildunterschriften der Diagramme und der Trend. Mit der Maus darüberfahren oder am Handy antippen: Ein Kästchen erklärt
  den Begriff in 1–2 Sätzen, z. B. was der Median ist, was „leer“ und „voll“ bei der Kapazität bedeuten oder was das BMS
  beim Ausgleich tut.
- **Neu – Zustandsbericht:** Die Zahlen in den Zeilen und Spalten dieser Begriffe erklären sich genauso, mit Modul bzw.
  Zelle und Tag als Überschrift. Im Verlauf z. B. „Modul 3 · 05.12.26: Tiefste Zelle 75 mV unter dem Median des Turms,
  beim tiefsten Ladestand des Tages (11 %). Gelb: 60 mV oder mehr unter dem Median des Turms (Warnschwelle)“. Ohne
  Erklärung bleiben Werte, die für sich sprechen oder die das BMS nicht näher beschreibt (Seriennummer, Spannung,
  Strom, Leistung, Temperatur Akku).
- Am Handy: nochmal tippen, daneben tippen oder scrollen blendet das Kästchen aus; Scrollen, das auf einer Tabelle
  beginnt, zeigt nichts. Das Kästchen bleibt im sichtbaren Ausschnitt, auch wenn die Seite breiter ist als der
  Bildschirm (gilt jetzt auch für das Kästchen der Diagramme). Beim Drucken bleibt nichts davon sichtbar, auch die
  Unterstreichung nicht. Das Fenster „Verlauf & Bericht“ bleibt unverändert.

## Akku-Zellen: Werte-Kästchen am Handy auch beim Wischen (Akku-Zellen 0.41.1) · Paket 1.53.2
Nach dem Update: Seite neu laden; für den Bericht den Zustandsbericht neu herunterladen. Keine Blueprints, keine Helfer,
kein Neustart.

- **Behoben – Handy:** Im Fenster „Verlauf & Bericht“ und im Zustandsbericht zeigte das Werte-Kästchen am Handy nur beim
  Antippen etwas – mit dem Finger seitlich über ein Diagramm wischen tat nichts. Jetzt wandern Linie und Kästchen mit dem
  Finger von Tag zu Tag. Das Kästchen steht dann über dem Finger statt darunter und bleibt nach dem Loslassen stehen;
  Tippen daneben oder Scrollen blendet es aus. Senkrecht wischen scrollt wie bisher. Erst halten, dann ziehen markiert
  keine Achsenbeschriftung mehr. Mit der Maus ändert sich nichts.

## Akku-Steuerung: mit 2.0 keine „Einrichtung“ mehr (Akku-Steuerung 0.41.1) · Paket 1.53.1
Nach dem Update: Seite neu laden. Keine Blueprints, keine Helfer, kein Neustart.

- **Behoben – nur mit der Integration „Fronius Battery Manager“ (2.0):** Die Karte zeigte dort die Zeile „Einrichtung:
  Die Automation fehlt für …“ und bot an, Automationen aus den Blueprints dieses Pakets anzulegen. 2.0 steuert diese
  Funktionen selbst; eine solche Automation sieht es als alte Automation und schaltet dann nur noch auf Beobachten.
  Jetzt gibt es mit 2.0 weder die Zeile noch das Fenster „Einrichtung“ – auch nicht deren Hinweise „… ist noch
  ausgeschaltet“ und „Mehrere Automationen an“ (was der Status einer Funktion unter 2.0 meldet, bleibt wie ab 1.53.0).
  Wer dort früher über das Fenster Automationen angelegt hat, löscht sie unter Einstellungen → Automationen & Szenen.
  Ohne 2.0 ändert sich nichts.
- **Geändert – beim Start von Home Assistant:** Solange HA noch startet, fragt die Einrichtung nicht nach fehlenden
  Automationen (wie schon „Keine Automation“ ab 1.53.0) – Automationen und Integrationen laden dann womöglich noch.

## Akku-Steuerung: Lade-Grenze – höchste Ladeleistung des Akkus; Akku-Zellen: Werte beim Überfahren im Zustandsbericht und im Fenster „Verlauf & Bericht“ (Akku-Steuerung 0.41.0, Akku-Zellen 0.41.0, Blueprints Lade-Grenze, Lade-Bremse, Wochenbericht) · Paket 1.53.0
Kein Neustart, keine neue Begleit-Integration. Drei neue Helfer (in der Karte „Helfer anlegen“ oder aus der
Helfer-Datei), ein neuer Blueprint (nur wer ihn nutzen will, legt eine Automation daraus an – von Hand oder in der Karte über
„Einrichtung“). Wer die Lade-Bremse oder
den Wochenbericht nutzt: „Blueprints aktualisieren“ – die Lade-Bremse gibt danach beim Lösen an die Lade-Grenze zurück.
Danach Seite neu laden (steht in „Akku-Info“ unten nicht „Akku-Steuerung 0.41.0“ und „Akku-Zellen 0.41.0“: Strg+F5 bzw.
Browser-Cache leeren) und den Zustandsbericht neu herunterladen.

- **Neu – Lade-Grenze** (Blueprint `fronius_akku_lade_grenze.yaml`, englisch `…_en.yaml`): Der Akku lädt aus PV höchstens
  mit der eingestellten Leistung (Standard 5 kW) – ab einem Ladestand (Standard 80 %) oder mit „Immer begrenzen“ bei
  jedem Ladestand. Was er darüber nicht nimmt, geht ins Netz. Lädt der Akku mit mindestens 80 % der Grenze, stellt die
  Automation den Speicher-Steuermodus auf „PV-Ladebegrenzung“ und schreibt die Grenze; lädt er 2 Minuten nicht mehr,
  fällt der Ladestand 3 Punkte unter den Startwert, bei Stromausfall oder Stufe „Aus“ stellt sie die Begrenzung aufs
  Maximum und den Steuermodus zurück auf „auto“. Nachts und beim Entladen steht der Wechselrichter also wie bisher auf
  „auto“. Nur im Akku-Modus „Automatik“ und nur fürs Laden aus PV; Laden aus dem Netz, Entladen, Ladesperre und
  Kalibrierhilfe haben Vorrang, danach greift die Grenze von selbst wieder. Hält Laden & Halten über die Entladesperre,
  bleibt die Grenze stehen (an einer echten Anlage noch nicht ausprobiert). Geprüft wird alle 30 s zur Sekunde 15 und
  45; jeder Schreibbefehl wird kontrolliert und bis zu dreimal wiederholt, Warnungen höchstens alle 30 Minuten. Stufen
  „Aus“, „Nur beobachten“, „Aktiv“; nach dem Anlegen „Aus“.
- **Geändert – Lade-Bremse:** Sie hat Vorrang vor der Lade-Grenze. Greift sie ein, während die Lade-Grenze begrenzt,
  merkt sie sich das jetzt auch, wenn der Steuermodus schon auf „PV-Ladebegrenzung“ steht; beim Lösen gibt sie an die
  Lade-Grenze zurück (Begrenzung auf deren Wert, Steuermodus bleibt, keine eigenen Aktionen). Ohne Lade-Grenze ändert
  sich nichts. Zwei neue, optionale Eingaben (Stufe und Merker der Lade-Grenze) mit Vorgaben aus der Helfer-Datei.
- **Karte (Akku-Steuerung 0.41.0):** Lade-Grenze unter „Zellschutz“, sobald `input_select.akku_lade_grenze` existiert
  (`charge_cap: false` blendet sie aus): Regler „Höchstens“ (0,5–10 kW), Schalter „Immer begrenzen“, Regler „Ab
  Ladestand“ (20–95 %), Status („begrenzt gerade auf 5 kW“, „bereit – …“, „wartet – die Lade-Bremse greift ein“,
  „würde gerade … begrenzen“). Begrenzt sie, steht im Kopf „Das Laden ist begrenzt“, in der Zeile „Wechselrichter“
  „Lade-Grenze aktiv“ und in der Kachel „Steuermodus“ „Laden höchstens …“ – nicht mehr „von außen gesteuert“.
  „Alles zurücksetzen“ lässt sie wie die Bremsen stehen und schreibt dann nichts an den Wechselrichter. Kartenformular,
  Kompaktansicht, Seite „Steuerung“ und Prüfstand kennen sie; Texte in allen 12 Sprachen.
- **Neu – Einrichtung legt die Lade-Grenze an** (Akku-Steuerung 0.41.0): Das Fenster „Einrichtung“ bietet Admins auch
  die Automation der Lade-Grenze an – mit der neuen Auswahl „PV-Ladebegrenzung“ (an fronius_modbus erkannt), wahlweise
  dem Notstrom-Sensor und denselben Helfern wie die Karte. Sie entsteht eingeschaltet: auf „Aus“ tut sie nichts, auf
  „Beobachten“ schreibt sie nur ins Logbuch, in den Wechselrichter erst auf „Aktiv“. Steht die Lade-Grenze auf „Aktiv“
  oder sagt ihr Merker, dass sie gerade begrenzt, legt die Karte nichts an und entfernt nichts – der erste Lauf schriebe
  sonst in den Wechselrichter. Sie ist eine Wahl, keine Grundfunktion: Steht ihre Stufe auf „Aus“, nennt die Zeile
  „Einrichtung: Die Automation fehlt für …“ sie nicht und im Fenster ist sie nicht vorausgewählt. Der
  Speicher-Steuermodus muss dafür die Option `pv_charge_limit` kennen. Texte in allen 12 Sprachen.
- **Wochenbericht:** Die Stufe der Lade-Grenze steht in der Standardliste der beobachteten Stufen (nach „Blueprints
  aktualisieren“; wer die Liste selbst gesetzt hat, ergänzt sie).
- **Helfer:** `input_select.akku_lade_grenze` (Stufe), `input_text.akku_lade_grenze_werte` (Grenze, Startwert, immer)
  und `input_text.akku_lade_grenze_merker` in der Helfer-Datei und in „Helfer anlegen“ – jetzt 61 Helfer.
- **Doku:** README, Fronius-Anleitung (neuer Abschnitt, Voraussetzungen, Einrichtung, Test, Karten-Einstellungen,
  Lade-Bremse), Anleitung und Guide (auch „Einrichtung in der Karte“); Bilder der Akku-Steuerung (Karte,
  Kompaktansicht, Prüfstand, Seite „Steuerung“, Blueprints aktualisieren, Helfer anlegen, Einrichtung) neu, Deutsch und
  Englisch.
- **Neu – Zustandsbericht (HTML):** Mit der Maus über ein Diagramm fahren (am Handy antippen) – eine senkrechte Linie
  springt auf den nächsten Tag, ein Kästchen zeigt alle Werte dieses Tages: Datum, Ladestand, je Modul bzw. bei den
  Zellen die vier schwächsten (der schwächste fett, über der Warn-/Alarmschwelle gelb/rot), Ausgleich, Kapazität,
  Sprünge, Feinkalibrierung, Trend und die Markierungen des Tages. Geht für jeden Zeitraum – bisher gab es bei mehr als
  45 Tagen im Bericht keine Werte beim Überfahren der Linien. Beim Drucken unsichtbar.
- **Neu – Farbhinweis:** gelbe und rote Felder der Tagestabelle nennen beim Überfahren ihre Schwelle
  (`warn_mv` / `alarm_mv`).
- Unter „Erstellt am“ steht ein Tipp dazu (nicht im Druck). Öffnet ein Programm den Bericht ohne Skripte (etwa eine
  Mail-Vorschau), fehlen Tipp und Kästchen, die Punkte zeigen ihre Werte wie bisher.
- **Neu – Kästchen auch im Fenster „Verlauf & Bericht“** (Akku-Zellen 0.41.0): Dieselben Werte zeigen jetzt die
  Diagramme im Fenster selbst – Module, Zellen, Ausgleich, Kapazität und Sprünge –, ohne erst den Bericht
  herunterzuladen. Maus: Linie und Kästchen folgen dem Zeiger; Handy: antippen, Tippen daneben oder Scrollen blendet es
  aus. Farben aus dem Home-Assistant-Thema (hell und dunkel).
- **Neu – Release-Anhänge:** Ab 1.53.0 hängen alle Dateien aus `dist/` einzeln an jedem Release; der Marketplace lädt
  sie von dort und zeigt eine Download-Zahl. Für Nutzer ändert sich nichts. Zur Begleit-Integration gehört ab 1.3.2
  `byd_hvs_logger.zip`.
- **Geändert – Akku-Steuerung mit 2.0:** Ist die Integration „Fronius Battery Manager“ (2.0) eingerichtet, steht bei
  einer Funktion nicht mehr „Keine Automation – schaltet nichts“, „Automation ist aus“ oder „nicht verfügbar“ samt Rat
  „Einschalten“. Dort steuert die Integration selbst und die alte Automation soll aus sein – eingeschaltet ließe sie 2.0
  nur beobachten. Stattdessen fragt die Karte 2.0, was es je Funktion tut, und meldet, was nicht passt: „In 2.0 aus –
  schaltet nichts“, „2.0 beobachtet nur – alte Automation an“, „2.0 auf Beobachten – schaltet nicht“, „2.0 nicht
  bereit“, „2.0 nicht geladen“, „2.0 liest anderen Helfer“ – mit Hinweis, wo man es ändert. Antwortet 2.0 nicht
  (ältere Fassung), bleibt nur „Mehrere Automationen an“. Ohne 2.0 ändert sich nichts.
- **Geändert – Akku-Steuerung beim Start von HA:** Solange HA noch startet, meldet die Karte weder „Keine Automation“
  noch „Mehrere Automationen an“ – Automationen und Integrationen laden dann noch, die Meldung wäre oft falsch.

## Akku-Zellen: „Rückstand“ zeigt auch ohne Ergebnis etwas, mehrere Türme richtig zugeordnet (Akku-Zellen 0.39.1, Begleit-Integration 1.3.1) · Paket 1.52.1
Nach dem Update: Seite neu laden (steht in „Akku-Info“ unten nicht „Akku-Zellen 0.39.1“: Strg+F5 bzw. Browser-Cache
leeren). Keine Blueprints, keine Helfer. Für die Gründe im Tooltip: Begleit-Integration 1.3.1 und danach HA neu starten.

- **Behoben – nur mit aktiviertem Sensor „Rückstand je Modul (experimentell)“:** War der Sensor aktiv, hatte aber
  noch kein Ergebnis, zeigte die Karte gar nichts – keine Zeile im Modulkasten, keine Kachel im Modul-Fenster. Man
  konnte nicht sehen, ob er wartet, rechnet oder ob etwas schiefging. Jetzt steht dort „noch offen“ (erster Lauf steht
  aus, etwa 3 Minuten nach dem Einschalten), „rechnet …“, „Fehler“ oder „keine Daten“; der Tooltip nennt den Grund
  (z. B. ein Modul ohne Zellwerte in der letzten Stunde) und den letzten Lauf. „noch offen“ und „Fehler“ gehen schon
  mit der Begleit-Integration 1.3.0, „rechnet …“ und die Gründe erst ab 1.3.1.
- **Behoben – mehrere Türme:** Fehlte einem Turm das Ergebnis, konnten die Werte des nächsten Turms am falschen Turm
  stehen (die Integration reihte nur die Türme mit Ergebnis, die Karte nahm die Stelle Turm − 1). Ab Integration 1.3.1
  nennt der Sensor die Turmnummer je Stelle (`tuerme`), die Karte ordnet danach zu.

## Akku-Zellen: „Rückstand“ je Modul – gemessen beim Laden, experimentell, ab Werk aus (Akku-Zellen 0.39.0, Begleit-Integration 1.3.0) · Paket 1.52.0
Nach dem Update: Seite neu laden (steht in „Akku-Info“ unten nicht „Akku-Zellen 0.39.0“: Strg+F5 bzw. Browser-Cache
leeren). Keine Blueprints, keine Helfer. Für die neue Zeile: Begleit-Integration 1.3.0 und danach HA neu starten.

- **Neu, experimentell – wo ein Modul steht:** Die Begleit-Integration (ab 1.3.0) hat einen Sensor „Rückstand je Modul
  (experimentell)“. Er sagt, wie viel Ladung ein Modul weniger hat als der Median der Module seines Turms, in Ah mit
  Spanne. Gemessen wird beim Laden: Jede Zelle kreuzt bei etwa 60 % eine kleine Stufe in der Spannung; kreuzen die
  Zellen eines Moduls sie später, fehlt ihnen Ladung. Dafür lernt die Integration zuerst den Widerstand jeder Zelle
  aus Stromsprüngen (ab 100 Sprüngen; beim ersten Mal aus bis zu 10 Tagen, die der Recorder noch hält). Zwischen zwei Messungen rechnet sie mit den Ausgleichsminuten
  weiter, die Spanne wächst mit jedem Tag; nach 6 Wochen ohne Messung gibt es keine Zahl mehr. Gemessen wird nur bis
  6 A Ladestrom – wer nie so sanft durch 60 % lädt, bekommt keine Messung („wartet“, der Tooltip nennt den Grund).
- Der Sensor ist **ab Werk deaktiviert** und rechnet nur, solange er aktiviert ist (Einstellungen → Geräte & Dienste →
  BYD HVS/HVM Logger → Entitäten → Sensor anklicken → ⚙ → Aktivieren). Er legt keine Langzeitstatistik an.
- Ist er aktiviert, zeigt die Karte Akku-Zellen in jedem Modulkasten eine Zeile „Rückstand“ mit der Marke „exp.“:
  „lernt 47/100“, „wartet“, nach einer Messung z. B. „1,0 Ah ±0,5“ oder „gleichauf“ (innerhalb der Spanne), später
  „zu alt“ oder „unbekannt“ (nach einer Lücke von über 2 Stunden in den Daten). Gerechnete Werte (seit der Messung
  weitergeführt) sind etwas blasser. Der Tooltip erklärt Messung, Spanne und Status; im Modul-Fenster gibt es dazu
  eine Kachel. Beim Abspielen eines Tages ist die Zeile aus; `module_lag: false` (auch im Formular: „Rückstand je Modul
  (experimentell)“) blendet sie trotzdem aus.
- Ohne den Sensor (oder deaktiviert, nicht verfügbar) bleibt die Karte genau wie 0.38.1.
- **Nur an einer HVS geprüft**, beim Laden aus dem Netz mit weniger als 5 A im Winter. HVM, stärkerer Strom und Sommer sind
  ungeprüft.

## Akku-Zellen: Zeile „Ausgleich“ passt auch in schmale Modulkästen (Akku-Zellen 0.38.1) · Paket 1.51.1
Nach dem Update: Seite neu laden (steht in „Akku-Info“ unten nicht „Akku-Zellen 0.38.1“: Strg+F5 bzw. Browser-Cache
leeren). Keine Blueprints, keine Helfer, kein Neustart, die Integration bleibt 1.2.0.

- **Besser lesbar – nur mit aktiviertem Sensor „Ausgleich aufgeholt (experimentell)“:** Bei fünf Modulen nebeneinander
  in der Ansicht „Neu“ stand „Ausgl…“. Die Marke „exp.“ steht jetzt klein hochgestellt am Wort statt in einem Rahmen,
  die Abstände sind etwas enger; „Ausgleich“, „exp.“, „30 T“ und der Wert passen ganz hinein. In langen Sprachen
  (Italienisch, Polnisch, Kroatisch, Slowakisch) kann das Wort in den schmalsten Kästen noch gekürzt werden; Wert und
  Marke bleiben immer sichtbar, der Tooltip zeigt alles.
- Ohne den Sensor ändert sich nichts.

## Akku-Zellen: „Ausgleich 30 T“ je Modul – experimentell, ab Werk aus (Akku-Zellen 0.38.0, Begleit-Integration 1.2.0) · Paket 1.51.0
Nach dem Update: Seite neu laden. Steht in „Akku-Info“ ganz unten danach nicht „Akku-Zellen 0.38.0“: Strg+F5 (Mac:
Cmd+Shift+R, Safari: Option+Cmd+R), sonst den Browser-Cache leeren; in der Companion-App „Frontend-Cache zurücksetzen“.
Keine Blueprints, keine Helfer. Für die neue Zeile: Begleit-Integration 1.2.0 und danach HA neu starten.

- **Neu, experimentell – Ausgleich je Modul:** Die Begleit-Integration (ab 1.2.0) hat einen Sensor „Ausgleich aufgeholt
  (experimentell)“. Er rechnet aus den Ausgleichsminuten im Tagesarchiv, wie viel ein Modul in 7, 30 und 90 Tagen
  gegenüber dem Median seines Turms durch den Ausgleich aufgeholt hat (+) bzw. mehr ausgeglichen wurde (−), in Ah
  (Minuten × 66 mA). Das ist keine Messung und sagt nicht, wo ein Modul steht – nur, wie stark der Ausgleich an ihm
  gearbeitet hat. Der Sensor ist **ab Werk deaktiviert**; wer ihn ausprobieren will, aktiviert ihn bewusst
  (Einstellungen → Geräte & Dienste → BYD HVS/HVM Logger → Entitäten → Sensor anklicken → ⚙ → Aktivieren). Er legt keine Langzeitstatistik an.
- Ist er aktiviert, zeigt die Karte Akku-Zellen in jedem Modulkasten eine Zeile „Ausgleich“ mit der Marke „exp.“ und
  dem Wert für 30 Tage (z. B. „30 T +1,8 Ah“; in schmalen Kästen wird nur das Wort gekürzt). Der Tooltip nennt 7/30/90 Tage, die gezählten Tage und wie gerechnet wird. Im Modul-Fenster gibt es dazu eine Kachel.
  Beim Abspielen eines Tages ist die Zeile aus (der Wert gilt für heute). `balance_gain: false` (auch im Formular: „Ausgleich je Modul (experimentell)“) blendet sie trotzdem aus.
- Ohne den Sensor (oder deaktiviert, nicht verfügbar) bleibt die Karte genau wie 0.37.0.
- Importierte Logger-Tage, an denen der Ausgleich nur teilweise mitgeschrieben wurde (letztes Modul 0, die anderen
  viel), zählen nicht mit; ebenso Tage mit anderer Modulzahl im Turm. Mehrere Türme: jeder gegen seinen eigenen Median.
- Geprüft: 16 Tests der Rechnung mit erfundenen Tagen; Wegwerf-HA 2026.12.0 und 2024.11.3 mit erfundenem Archiv – ab
  Werk deaktiviert, in der Oberfläche über ⚙ → Aktivieren eingeschaltet, Werte wie gerechnet, nach dem Neustart
  unverändert, Diagnose, Start ohne Archiv („unbekannt“), Karte mit dem echten Sensor, hassfest ohne Fehler;
  Testseite mit und ohne Sensor (1 und 3 Türme, HVS/HVM, Handy, 12 Sprachen, Abspielen); Hauptansicht ohne Sensor
  gleich wie 0.37.0.

## Akku-Zellen: Zeitraum 7 und 14 Tage in „Verlauf & Bericht“ und im BMS-Log (Akku-Zellen 0.37.0) · Paket 1.50.0
Nach dem Update: Seite neu laden. Steht in „Akku-Info“ ganz unten danach nicht „Akku-Zellen 0.37.0“: Strg+F5 (Mac:
Cmd+Shift+R, Safari: Option+Cmd+R), sonst den Browser-Cache leeren; in der Companion-App „Frontend-Cache zurücksetzen“.
Keine Blueprints, keine Helfer, kein Neustart.

- **Neu – 7 und 14 Tage:** „Verlauf & Bericht“ (Module, Zellen, Ausgleich, Kapazität) hat jetzt die Zeiträume 7, 14,
  30, 90, 365 Tage und alles; das BMS-Log 7, 14, 30, 90 Tage und alles. So lassen sich die letzten Tage genauer ansehen,
  z. B. nach einem Vollladen oder einer Feinkalibrierung. Vorgabe bleibt 90 Tage. Am Handy passen die sechs Zeiträume
  in eine Zeile (Deutsch; in längeren Sprachen bricht „alle“ in die zweite).
- **Genauer – Zellen bei wenigen Tagen:** Die Tabelle vergleicht je Zelle den Median der ersten und der letzten 7 Tage.
  Bei weniger als 14 Tagen überschnitten sich beide – bei 7 Tagen waren es dieselben, jede Zelle zeigte „Änderung 0“.
  Jetzt sind Anfang und Ende gleich lang ohne Überschneidung (z. B. je 2 Tage bei 5 Tagen); Spaltenköpfe und ein
  Hinweis nennen die Zahl. Bei einem Tag gibt es keinen Vergleich („–“). Ab 14 Tagen bleibt alles wie bisher.
- **Genauer – Ausgleich:** Das gleitende Mittel über 7 Tage nimmt jetzt auch die Tage vor dem Zeitraum mit. Bisher
  begann jede Kurve mit dem Wert eines einzelnen Tages (bei 30 und 90 Tagen ändern sich nur die ersten 6 Punkte; die
  Tabelle bleibt gleich).
- **Genauer – Kapazität:** „Im Zeitraum entnommen … ≈ … volle Zyklen“ unter 10 Zyklen mit einer Kommastelle (bei 7 Tagen
  sonst oft „≈ 0“ oder „≈ 1 volle Zyklen“).
- Fehlt ein Median (Zelle ohne Wert), steht „–“ statt „– mV“ bzw. „null mV“ im kopierten Text.
- Geprüft auf der Testseite mit einem erfundenen Archiv bis gestern (voll, 13 Tage, 2 Tage, 1 Tag, leer; „Tage bis
  10 %“ an und aus): keine Fehlwerte; 30/90/365/alles gleich wie 0.36.0 bis auf die ersten 6 Ausgleich-Punkte;
  Zustandsbericht (HTML und Text) und Hauptansicht unverändert; Handy 375 px.

## Akku-Steuerung: Kachel „Steuermodus“ zeigt die Entladesperre von Laden & Halten auch ohne Register-Sensoren (Akku-Steuerung 0.38.5) · Paket 1.49.1
Nach dem Update: Seite neu laden. Keine Blueprints, keine Helfer, kein Neustart.

- **Behoben – nur bei „Halten über Entladesperre“:** Ohne die drei optionalen Register-Sensoren (`storctl_entity`,
  `outwrte_entity`, `inwrte_entity`) stand oben „Der Akku hält … – Das Entladen ist gesperrt“, in der Kachel
  „Steuermodus“ daneben aber „Automatik / Wechselrichter selbst“. Kopf und Status nahmen den Merker von Laden & Halten,
  die Kachel nur die Register. Jetzt entscheiden Status, Kopf und Kachel gemeinsam.
- **Woher die Karte die Sperre kennt:** zuerst wie bisher aus den drei Register-Sensoren. Fehlen sie, aus dem
  Speicher-Steuermodus von fronius_modbus – nur, wenn es genau einen gibt und seine Auswahl `block_discharging` kennt
  (wie der Blueprint Laden & Halten). Weiß die Karte es so nicht (keiner, mehrere oder nicht verfügbar), gilt die
  Sperre wie bisher im Status 4 Minuten nach dem Start als gesetzt.
- **Geändert ohne Register-Sensoren:** Steht der Speicher-Steuermodus nach 4 Minuten nicht auf `block_discharging`,
  zeigt der Status jetzt „an, aber das Entladen ist gerade nicht gesperrt – neuer Versuch innerhalb von 5 min“ statt
  „hält“ – wie schon bisher mit den Register-Sensoren. Mit den Register-Sensoren ändert sich nichts.

## Akku-Zellen: Version in „Akku-Info“, Hinweis bei alter Fassung im Browser, Prüfung je Monat; genauer „leer/voll“ (Akku-Zellen 0.36.0, Akku-Bilanz 0.5.0) · Paket 1.49.0
Nach dem Update: Seite neu laden. Steht in Akku-Zellen ganz unten in „Akku-Info“ danach nicht „Akku-Zellen 0.36.0“:
Strg+F5 (Mac: Cmd+Shift+R, Safari: Option+Cmd+R), sonst den Browser-Cache leeren; in der Companion-App: Einstellungen →
Companion App → Fehlerbehebung → *Frontend-Cache zurücksetzen*. Keine Blueprints, keine Helfer, kein Neustart.

- **Neu – welche Fassung läuft:** Ganz unten in „Akku-Info“ steht „Akku-Zellen 0.36.0 · Paket 1.49.0“, dieselbe Zeile
  am Ende des kopierten Textes. Die Paket-Version meldet die Lade-Datei des Pakets (`ha-byd-hvs-hvm-logger.js`); wer die
  Karten einzeln einbindet, sieht nur die Kartenversion.
- **Neu – Hinweis bei alter Fassung:** Akku-Zellen holt die Lade-Datei einmal je Seite am Zwischenspeicher vorbei.
  Liegt auf dem Server schon eine neuere Paket-Version als die, die der Browser ausführt, steht oben in der Karte ein
  gelber Hinweis mit beiden Versionen. Dabei liegt die neue Fassung schon im Zwischenspeicher – ein normales Neuladen
  genügt; der Hinweis nennt, was danach hilft, falls nicht (Strg+F5, Browser-Cache leeren, in der App den Frontend-Cache
  zurücksetzen). Ist die Lade-Datei nicht erreichbar oder nicht im Spiel (Karten einzeln eingebunden), gibt es keinen
  Hinweis und keine Fehlermeldung. **Wichtig:** Der Hinweis hilft erst ab dem nächsten Update – ein Browser, der noch
  eine ältere Fassung im Zwischenspeicher hat, kennt ihn nicht. Für dieses Update: siehe „Nach dem Update“ oben.
- **Neu – Prüfung je Monat:** Bisher prüfte die Karte nur die Summe über die ganze Statistik (seit 0.35.0). Jetzt auch
  jeden Monat: Kam in einem Monat mehr heraus als hinein – um mehr als einen vollen Akku –, kann die Statistik dort
  nicht stimmen (mehr als den Inhalt zu Monatsbeginn kann der Akku nicht abgeben). Sieht die Summe stimmig aus, bleibt
  der Wirkungsgrad stehen, die Kachel wird gelb („Statistik prüfen“), und der Hinweis nennt diese Monate mit einem
  geschätzten Wirkungsgrad ohne sie (im ⓘ höchstens sechs Monate, in „Akku-Info“ alle). Ist schon die Summe unmöglich,
  nennt der bisherige Hinweis die Monate dazu. Akku-Bilanz, Reiter „Lebenslauf“: dasselbe im Hinweis unter der Tabelle.
  Die Grenze ist bewusst ohne Wirkungsgrad gerechnet (raus − rein > ein voller Akku) – das geht bei keinem Akku, auch
  nicht bei sehr gutem Wirkungsgrad.
- **Genauer:** „Noch keine Messung im Zeitraum“ (Verlauf, nutzbare Kapazität) nennt jetzt die Grenzen, die das Archiv
  wirklich verwendet: leer = tiefste Zelle ≤ 2,865 V unter 30 % oder Ladestand ≤ 2 %, voll = höchste Zelle ≥ 3,64 V oder
  Ladestand ≥ 99,5 %. Bisher stand nur „BMS setzt auf 1 %“ – das stimmt nicht immer. Die Anleitung nennt dieselben
  Grenzen.
- **Anleitung:** „Nach dem Update“, die Update-Tabelle und die Fehlerbehebung „Neue Funktion fehlt nach Update“ sagen
  jetzt, wo die Version steht und was der Reihe nach hilft: neu laden, Strg+F5 (Tasten je Browser), Browser-Cache leeren
  bzw. in der App den Frontend-Cache zurücksetzen; bei selbst eingetragener Ressource die Zahl nach `?v=` erhöhen.
- **Stand der Prüfung:** Testseiten mit erfundenen Zahlen: zwei unmögliche Monate bei stimmiger Summe (Wert bleibt,
  gelb, Monate genannt), Lücke über ein Jahr (bisheriger Hinweis plus Monatsliste, im ⓘ gekürzt), junge Statistik,
  knapp, normal; Akku-Bilanz ebenso. Hinweis „alte Fassung“: Server neuer (Hinweis), gleich, älter, nicht erreichbar und
  ohne Lade-Datei (kein Hinweis). Gegen den bisherigen Stand: Hauptansicht der Akku-Zellen-Karte gleich
  (`dev/akku-zellen-vergleich.mjs`), Akku-Bilanz in allen Tariffällen gleich (`dev/akku-bilanz-gleich.mjs`). Handy
  (375 px, Französisch): Hinweis, „Akku-Info“ mit Monatsliste und Versionszeile – nichts abgeschnitten. **Wegwerf-HA
  2026.12.0** (`dev/b089/pruefstand.sh`, Chrome mit Zwischenspeicher, Paket unter `/local`): 1.48.0 unter fester Adresse
  durch 1.49.0 überschrieben – F5, erneuter Aufruf und Strg+F5 zeigten weiter 1.48.0, erst Cache leeren brachte 1.49.0.
  Danach neuere Lade-Datei unter gleicher Adresse: Hinweis erscheint, ein normales Neuladen bringt die neue Fassung,
  Hinweis weg. Neue Adresse wie beim Marketplace: neue Fassung schon mit F5, kein Hinweis. Keine Fehlermeldung in der
  Konsole. Grenzen: Chrome ohne Fenster, Neuladen per Skript ausgelöst; nicht geprüft mit Marketplace/HACS, Safari und
  Companion-App.

## Akku-Zellen und Akku-Bilanz: „–“ und Hinweis statt Wirkungsgrad über 100 %, wenn mehr raus als rein (Akku-Zellen 0.35.0, Akku-Bilanz 0.4.0) · Paket 1.48.0
Nach dem Update: Seite neu laden. Keine Blueprints, keine Helfer, kein Neustart.

- **Geändert:** Zeigen die Akku-Zähler der Energie-Einstellungen über die ganze Statistik mehr raus als rein, stand
  bisher ein Wirkungsgrad über 100 % da – ohne Erklärung. Jetzt steht „–“ und ein Hinweis:
  - **Mehr, als ein zu Beginn voller Akku erklärt:** „Statistik prüfen“, Kachel gelb. Das kann kein Akku; meist fehlt
    ein Stück der Langzeitstatistik oder ein Zähler wurde gewechselt. Die Erklärung mit beiden Summen und dem Weg zur
    Statistik-Seite (Einstellungen → Werkzeuge → Statistik, ältere Versionen: Entwicklerwerkzeuge → Statistik) steht im ⓘ
    der Kacheln „rein / raus“ und „Wirkungsgrad“ (am Handy durch Antippen) und in „Akku-Info“ als Absatz unter der
    Tabelle (auch im kopierten Text). Sind die beiden Sensoren
    Lebensdauer-Zähler (`total_increasing`, Wh/kWh/MWh), die mindestens so viel zählen wie die Statistik, steht ihr
    Zählerstand mit Wirkungsgrad dabei.
  - **Sonst:** „noch zu wenig Daten“ – der Akku war beim Beginn der Statistik geladen; das gibt sich mit weiteren
    Ladungen.
  - **Akku-Bilanz, Reiter „Lebenslauf“:** dasselbe für die Kachel „Wirkungsgrad“; die Erklärung steht als erster
    Hinweis unter der Tabelle.
- **Grenze:** „Statistik prüfen“, wenn raus − 97 % von rein mehr als ein voller Akku ist (er war zu Beginn höchstens
  voll, und Laden + Entladen kosten mindestens 3 %). So landet auch eine lange Statistik mit nur wenig mehr raus als rein
  dort und nicht bei „noch zu wenig Daten“. Ein voller Akku = Nennkapazität aus Typ und Modulen (Akku-Bilanz auch
  `capacity_kwh`); ist sie unbekannt, 30 kWh.
- **Was gleich bleibt:** Ist rein ≥ raus, ist alles wie bisher. Die Summen in „rein / raus“, die Monatswerte und
  `totals: bmu` sind unverändert. Die Karte berichtigt keine Statistik – das geht nur in Home Assistant.
- **Stand der Prüfung:** Testseiten mit erfundenen Zahlen. Akku-Zellen: Statistik mit Lücke (Hinweis, gelb, mit
  Zählerstand), dieselbe mit Tageszählern (ohne Zählerstand), junge Statistik („noch zu wenig Daten“), lange Statistik
  mit nur 5 kWh mehr raus („Statistik prüfen“), normal (Wert wie bisher), `totals: bmu` (BMU-Wert wie bisher).
  Akku-Bilanz: Lücke, jung, knapp, normal. Gegen den bisherigen Stand: Hauptansicht der Akku-Zellen-Karte gleich
  (`dev/akku-zellen-vergleich.mjs`), Akku-Bilanz in allen Tariffällen gleich (`dev/akku-bilanz-gleich.mjs`). Handy
  (375 px, Deutsch und Französisch): Kachel, ⓘ durch Antippen und „Akku-Info“ – nichts abgeschnitten. Nicht an einer
  echten Anlage mit lückenhafter Statistik gesehen.

## Laden & Halten: Entladesperre gleich nach dem Lösen der Lade-Bremse wieder setzen (Blueprint, Akku-Steuerung 0.38.4) · Paket 1.47.1
Nach dem Update: Seite neu laden, dann **Blueprints aktualisieren** (Akku-Steuerung → „Blueprints älter als das
Paket“). Keine Helfer, kein Neustart. Die Karte selbst ist unverändert; 0.38.4 bringt nur den neuen Blueprint-Stand mit.

- **Geändert – nur bei „Halten über Entladesperre“:** Greift beim Halten die Lade-Bremse ein (höchste Zelle hoch, die
  Sonne lädt kräftig), stellt sie den Speicher-Steuermodus auf `pv_charge_limit` – die Entladesperre ist so lange
  aufgehoben, die Bremse hat Vorrang (wie bisher). Löst sich die Bremse (z. B. eine Wolke, Laden unter 50 W), schreibt
  sie `auto` zurück. Bisher setzte Laden & Halten die Sperre erst bei der nächsten 5-Minuten-Prüfung wieder; bis dahin
  durfte der Akku entladen. Jetzt setzt es sie 10 Sekunden, nachdem der Merker der Bremse ausgegangen ist. Im Logbuch
  steht „Lade-Bremse gelöst – Entladesperre wieder gesetzt“; eine Meldung kommt dafür nicht. Scheitert das Setzen, gilt
  dasselbe wie bei der 5-Minuten-Prüfung (Warnung zur vollen und halben Stunde, neuer Versuch alle 5 Minuten).
- **Warum 10 Sekunden:** Die Bremse führt beim Lösen nach `auto` noch ihre eigenen Aktionen aus (z. B. ein Skript, das
  die Lade-/Entladeraten zurücksetzt). Laufen die ohne Warten, höben sie eine sofort gesetzte Sperre wieder auf. Greift
  die Bremse in den 10 Sekunden wieder ein, passiert nichts.
- **Was gleich bleibt:** Halten über die Notstromreserve (Vorgabe) ist nicht betroffen, ebenso das Ende von „Laden aus
  Netz“ und das Halten auf 100 % (dort greift die Bremse nicht ein). Wurde der Akku-Modus in den letzten 2 Minuten
  gewechselt, wartet Laden & Halten wie bisher, bis die Akku-Steuerung fertig ist; dann setzt die nächste
  5-Minuten-Prüfung die Sperre. Läuft kein Halten über die Entladesperre, löst das Lösen der Bremse nichts aus.
- **Stand der Prüfung:** im Wegwerf-Home-Assistant 2026.12.0 und 2024.11.3 mit der Lade-Bremse aus dem Paket und
  nachgebautem Wechselrichter; das Rücksetz-Skript der Bremse lief dabei ohne Warten und schrieb 4 s später `auto`.
  Halten über die Entladesperre, Bremse greift zweimal ein und löst sich: Sperre jeweils 9,9–10,2 s nach dem Lösen
  wieder gesetzt und 30 s später noch da, zwei Logbuch-Einträge, keine Meldung – auch nicht, als das Neusetzen in die
  Minuten nach der halben Stunde fiel, in denen die 5-Minuten-Prüfung melden würde. Ohne Halten löst das Lösen der Bremse
  nichts aus; wird das Halten während des Eingriffs ausgeschaltet, kommt danach keine Sperre. Mit dem Blueprint aus
  1.47.0 kam die Sperre erst mit der 5-Minuten-Prüfung (114 s und 235 s nach dem Lösen). Die bisherigen Prüfungen zum
  Halten über die Entladesperre (samt Paket 1.38.0) bestehen weiter, ebenso „Alles zurücksetzen“ mit Laden & Halten
  (nur 2026.12.0). Dabei zeigte sich die Grenze: Löst sich die Bremse weniger als 2 Minuten nach einem Moduswechsel,
  setzt erst die 5-Minuten-Prüfung die Sperre. Nicht eigens geprüft: ein Schreibfehler beim Neusetzen nach dem Lösen
  (gleicher Weg wie bei der 5-Minuten-Prüfung) und eigene Aktionen der Bremse, die länger als 10 s brauchen (heben sie
  die Sperre wieder auf, setzt sie wie bisher die 5-Minuten-Prüfung). An einer echten Anlage nicht geprüft.

## Akku-Steuerung: Hinweis, wenn der Steuermodus gleich nach einer Korrektur zurückfällt (Blueprint, Akku-Steuerung 0.38.3) · Paket 1.47.0
Nach dem Update: Seite neu laden, dann **Blueprints aktualisieren** (Akku-Steuerung → „Blueprints älter als das
Paket“). Keine Helfer, kein Neustart. Die Karte selbst ist unverändert; 0.38.3 bringt nur den neuen Blueprint-Stand mit.

- **Neu – Warnung bei Rückfall:** Steht der Speicher-Steuermodus gleich nach einer Korrektur der 5-Minuten-Prüfung
  (bis 1 Minute) wieder auf dem alten Wert, kommt zusätzlich „Akku-Steuerung – Achtung: Der Speicher-Steuermodus stand
  gleich nach der Korrektur wieder auf …“. Meist schreibt dann ein zweites Programm über Modbus in den Wechselrichter
  (ein anderes Modbus-Tool, eine zweite Integration oder Automation); die Meldung nennt das und das Protokoll von
  fronius_modbus. Als Meldung bei der Prüfung nur zur vollen und halben Stunde, im Logbuch jedes Mal; sie ersetzt die
  „korrigiert“-Meldung nicht. Hintergrund: Bei einem Nutzer fiel `charge_from_grid` nach jeder Korrektur nach 9 s auf
  `auto` zurück, und es kam nur alle 5 Minuten „korrigiert“ – Ursache war ein zweites Modbus-Programm.
- **Was nicht zählt:** Nur der genaue Rückfall auf den alten Wert. Wechselt der Akku-Modus oder setzt eine andere
  Automation einen anderen Steuermodus (Bremsen, Ladesperre, Laden & Halten), endet das Beobachten sofort ohne Hinweis.
  Erkannt wird ein Rückfall innerhalb einer Minute – fällt er später zurück, bleibt es bei „korrigiert“ alle 5 Minuten.
  Greift die Korrektur gar nicht, bleibt es bei der Warnung „ließ sich nicht stellen“ (auch wenn der Steuermodus dabei
  kurz „nicht verfügbar“ war).
  Die Meldung „korrigiert“ über die Netz-Lade-/Entladeleistung ist unverändert.
- **Nebenwirkung:** Nach einer Korrektur bleibt der Lauf bis zu 60 s offen (Beobachten). Ein Moduswechsel in dieser Zeit
  beendet das sofort; andere Auslöser warten so lange (Korrekturen sind selten).
- **Stand der Prüfung:** im Wegwerf-Home-Assistant 2026.12.0 und 2024.11.3 mit einem nachgestellten zweiten Programm,
  das den Steuermodus 9 s nach jedem Wechsel zurückschreibt: Hinweis in beiden Richtungen („Laden aus Netz“ → `auto`,
  „Automatik“ → `charge_from_grid`) im Logbuch, als Meldung nur zur vollen/halben Stunde; einmaliger Rückfall: nur
  „korrigiert“, der Lauf endet 60 s nach der Prüfung; Moduswechsel während des Beobachtens: sofort umgesetzt, kein
  Hinweis; `block_discharging` (wie Laden & Halten) während des Beobachtens: kein Hinweis; alle Schreibversuche
  scheitern, der Steuermodus ist dabei kurz „nicht verfügbar“: nur „ließ sich nicht stellen“. Die Fälle zur
  Netz-Ladeleistung (Paket 1.44.6) bestehen weiter. Mit dem Blueprint aus 1.46.1 kommt kein Hinweis. An einer echten
  Anlage nicht geprüft (der Wechselrichter war nur nachgebaut).

## „Alles zurücksetzen“ nicht mit der Integration „Fronius Battery Manager“ (Akku-Steuerung 0.38.2) · Paket 1.46.1
Nach dem Update: Seite neu laden. Keine Blueprints, keine Helfer, kein Neustart.

- **Geändert – Knopf „Alles zurücksetzen“ bei 2.0:** Ist die Integration „Fronius Battery Manager“ (Domain
  `fronius_battery_manager`, die künftige 2.0) eingerichtet, zeigt die Seite „Steuerung“ den Knopf nicht mehr. Grund:
  Mit ihr steuern keine Blueprint-Automationen; der Knopf sähe nicht, ob sie noch aufräumt, und könnte zu früh am
  Wechselrichter nachhelfen. Dort kommt das Zurücksetzen aus der Integration selbst. Ein Start, der noch aus einer
  offenen Seite stammt, endet dann ohne Nachhelfen. Ohne diese Integration ändert sich nichts.
- **Stand der Prüfung:** geprüft im Wegwerf-Home-Assistant 2026.12.0 (alle 13 Fälle des Knopfs, darunter der neue: mit
  einer Entität der Integration verborgen, ein Start ändert nichts, ohne sie wieder sichtbar) und 2024.11.3 (der neue
  Fall und „kein Admin“). Die Integration selbst war dabei nur nachgestellt (eine Entität mit ihrer Domain).

## SOC-Feinkalibrierung in „Verlauf & Bericht“ (Akku-Zellen 0.34.0) · Paket 1.46.0
Nach dem Update: Seite neu laden. Keine Blueprints, keine Helfer, kein Neustart; die Begleit-Integration bleibt, wie sie ist.

- **Neu – Feinkalibrierung im Teil „Kapazität“:** Das Diagramm „Sprung des Ladestands an den Enden“ zeigt jetzt auch die
  SOC-Feinkalibrierungen des BMS (violett): angezeigt minus Ziel, mit Vorzeichen – plus heißt wie bei „unten“, das BMS
  zeigte mehr, als drin war. Beim Überfahren: Datum, angezeigt → Ziel, wo das Nachführen endete („calibration stop“,
  nur für die letzten 90 Tage im BMS-Log) und ob binnen 24 Stunden doch noch „leer“ kam. In der Zusammenfassung steht
  die letzte Feinkalibrierung mit dem Schnitt der letzten fünf.
- **Warum:** Ein gesunder Akku erreicht 1 % / 2,85 V selten, weil der Wechselrichter vorher beim Mindest-Ladestand
  stoppt. Dann bleiben „Energie zwischen leer und voll“ und die roten Punkte „unten“ leer – Feinkalibrierungen kommen
  aber regelmäßig. Sie sind ein Hinweis, keine Messung der Kapazität: Das Ziel stimmt nicht immer (manchmal folgt binnen
  eines Tages doch noch „leer“). Das steht auch unter dem Diagramm.
- **Daten:** aus der BMS-Ereignisliste, die die Karte schon lädt (Feinkalibrierungen über die ganze Laufzeit). Ohne
  Feinkalibrierungen sieht der Teil aus wie bisher.
- **Stand der Prüfung:** Testseite mit erfundenen Daten: Feinkalibrierungen mit Sprüngen, nur Feinkalibrierungen (Akku
  nie leer), ohne Feinkalibrierungen, ganz ohne Daten, zwei Türme (Turm im Tooltip); dazu lokal eine echte
  Ereignisliste aus Home Assistant (mehrere Jahre). Bilder 15 und 20 neu, Deutsch und Englisch. Nicht
  im Wegwerf-Home-Assistant – die Karte liest nur Daten, die sie schon bekommt.

## Laden & Halten: Aus und gleich wieder Ein lässt die Reserve nicht mehr oben (Akku-Steuerung 0.38.1) · Paket 1.45.1
Nach dem Update: in der Karte Akku-Steuerung **Blueprints aktualisieren**.

- **Behoben – Laden & Halten aus und gleich wieder ein:** Wurde Laden & Halten ausgeschaltet und innerhalb von etwa
  20 Sekunden wieder eingeschaltet (etwa nach „Alles zurücksetzen“ oder einem Fehlgriff), wartete der Ende-Lauf noch,
  bevor er die Notstromreserve zurückstellt. Am Schluss schaltete er dann das neue Laden & Halten wieder aus. Der neue
  Start lief trotzdem weiter, hob die Reserve an (z. B. auf 80 %) und merkte sich keinen Wert von vorher. Ergebnis:
  Laden & Halten aus, Reserve oben, und auch der 15-Minuten-Takt konnte nichts mehr zurückstellen. Jetzt hört der
  Ende-Lauf auf, sobald Laden & Halten wieder an ist; der neue Start übernimmt und kennt den Wert von vorher. Ein Start,
  der in der Warteschlange stand, liest Schalter und Wert von vorher frisch und beginnt nicht, wenn Laden & Halten schon
  wieder aus ist.
- **Stand der Prüfung:** geprüft im Wegwerf-Home-Assistant 2026.12.0 und 2024.11.3: Laden & Halten lädt aus dem Netz,
  wird ausgeschaltet und 6 s später wieder eingeschaltet (Ladestand über dem Ziel) → hält bei 80 %, bleibt an, Wert von
  vorher 5 %; danach aus → Reserve wieder 5 %. Alter Stand 1.45.0 im selben Ablauf: Laden & Halten aus, Reserve 80 %,
  Wert von vorher 0. Dazu (2026.12.0): ausgeschaltet, während das Zurückschreiben scheitert (Ende-Lauf wartet 2 min),
  nach 5 s wieder ein → neu bleibt es an und hält bei 50 %, alt war es aus und die Reserve blieb auf 50 %. Wie bisher
  bestanden: Ende nach Zeit mit und ohne Zurückschreiben, Ausschalten von Hand und durch eine fremde Automation,
  Neustart, Stromausfall, Nachholen im 15-Minuten-Takt (Prüfstand B-079), Halten über die Entladesperre samt Update von
  1.31.1 (Prüfstand B-029) und „Alles zurücksetzen“ mit Laden & Halten. Nicht an einer echten Anlage nachgestellt.

## Knopf „Alles zurücksetzen“ auf der Seite „Steuerung“ (Akku-Steuerung 0.38.0) · Paket 1.45.0
Nach dem Update: Seite neu laden. Keine Blueprints, keine neuen Helfer, kein Neustart nötig.

- **Neu – Alles zurücksetzen:** Ganz unten auf der Seite „Steuerung“ (für Admins) bringt ein Knopf Akku und
  Wechselrichter in den Grundzustand. Was läuft, endet (Laden aus Netz, Laden & Halten, Zeitplan, Vollladen, Einspeisen,
  Spitzen kappen, ein eigener Zielwert im Eigenverbrauch …). Jede Funktion auf „Aktiv“ geht auf „Aus“, der
  Wechselrichter zurück auf Automatik. Die **Lade- und die Entlade-Bremse bleiben**, wie sie sind, denn sie schützen die
  Zellen; greift eine gerade ein, bleibt das so. „Nur beobachten“ bleibt ebenfalls. Eine Rückfrage zeigt vorher, was
  beendet und umgestellt wird.
- **So arbeitet er:** Die Karte stellt nur die Helfer um (Stufen, Laden & Halten, Modus). Jede Funktion räumt dann auf
  ihrem eigenen Weg auf, wie beim Schalten auf „Aus“. So geht die Notstromreserve auf den Wert von vorher, nie auf einen
  festen Wert. Die Seite zeigt, worauf sie noch wartet, auch auf Automationen, die gerade noch aufräumen (Laden & Halten
  stellt die Reserve z. B. erst 20 s nach dem Umschalten zurück). Läuft keine Funktion mehr, spätestens nach 5 Minuten,
  kontrolliert die Karte den Wechselrichter: Steuermodus „auto“, Raten 100 %, Eigenverbrauch „Automatisch“. Hängt er
  noch, schaltet sie liegengebliebene Eingriffs-Merker aus, stellt Steuermodus und Optimierung selbst auf „auto“ und ruft
  das Rücksetz-Skript auf (`reset_script`, sonst `script.reset_charging`, nur wenn es das gibt). Das tut sie nie,
  solange eine Bremse eingreift, und nie bei Notstrom: Dann ist der Knopf gesperrt, und Notstrom während des Wartens
  bricht ohne Nachhelfen ab. Ins Logbuch der Akku-Steuerung kommen der Start (was lief, welche Stufen vorher wie
  standen) und das Ergebnis („Zurückgesetzt“, „Zurückgesetzt · nachgeholfen: …“ oder „Achtung: Zurücksetzen
  unvollständig …“).
- **Unberührt:** Feineinstellungen, Zeitplan-Zeiten, Monatsspitzen, „zuletzt voll“, Schieberegler, Max-SoC und
  SoC-Minimum, die Schalter „Aus dem Netz laden“ und „AC laden“ am Wechselrichter und die Automationen selbst (sie
  bleiben eingeschaltet).
- **Grenzen:** Die Endkontrolle läuft im Browser, solange die Seite offen ist (auch nach dem Neuladen, höchstens
  10 Minuten nach dem Start). Wird die Seite vorher geschlossen, räumen die Funktionen trotzdem selbst auf; nur die
  Kontrolle danach fehlt. Die alten Stufen stehen im Logbuch; einen Knopf „Stufen wiederherstellen“ gibt es noch nicht.
  `reset_all: false` blendet den Knopf aus. Texte in allen 12 Sprachen.
- **Stand der Prüfung:** geprüft im Wegwerf-Home-Assistant 2026.12.0 und 2024.11.3 im echten Browser, je 12 Fälle (88
  Prüfungen): nichts läuft, kein Admin, Abbrechen, Handy-Breite; festgefahrener Wechselrichter mit und ohne
  Steuerregister (sofort nachgeholfen); Nachhelfen reicht nicht (Skript fehlt → „nicht alles zurückgesetzt“); Einspeisen
  läuft; Lade-Bremse greift ein und Entlade-Bremse greift ein (bleiben, nichts geschrieben); Laden & Halten lädt bzw.
  hält (Reserve zurück auf den Wert von vorher, „Zurückgesetzt“ erst nach dem Aufräumen); Kalibrierhilfe ohne
  Automation, Seite mitten im Warten neu geladen (nach 5 min nachgeholfen); Notstrom mitten im Warten (Abbruch ohne
  Nachhelfen, Knopf gesperrt). Am Prüfstand liefen die Automationen von Akku-Steuerung, Laden & Halten, Lade-Bremse,
  Einspeisen und Vollladen; die übrigen Stufen wurden nur umgestellt (ihr Aus-Weg ist unverändert). Nicht an einer
  echten Anlage nachgestellt.

## Einspeisen: ein nicht angenommener Zielwert gilt nicht mehr als gesetzt (Akku-Steuerung 0.37.5) · Paket 1.44.7
Nach dem Update: in der Karte Akku-Steuerung **Blueprints aktualisieren**. Kein Neustart nötig.

- **Behoben – Einspeisen hielt einen gescheiterten Schreibbefehl für gelungen und setzte dann „von Hand“ aus:** Zum
  Einspeisen stellt die Automation „Spitzen kappen und Einspeisen“ die Eigenverbrauchs-Optimierung auf „Eigener
  Zielwert“ und schreibt die Ziel-Einspeisung (z. B. 1.500 W). Nahm der Wechselrichter den Wert nicht an, stand dort
  noch der Parkwert 20 W – die Kontrolle danach prüfte aber nur das Vorzeichen, schrieb „speist 1500 W ein“ ins Logbuch,
  und drei Minuten später hielt die Automation die 20 W für einen Eingriff von Hand: „setzt aus: Zielwert wurde von Hand
  geändert“, pausiert bis zum nächsten Einschalten. Jetzt gilt ein Wert von 0 bis 200 W (der Parkwert) oder ein Wert,
  der sich beim Schreiben nicht bewegt hat, als nicht gesetzt: Die Automation versucht es nach etwa zwei Minuten wieder,
  und „speist … ein“ steht erst im Logbuch, wenn der Wert stimmt. Ebenso beim Spitzen kappen, wenn eine höhere Stufe
  nicht angenommen wird (bisher blieb es dann still bei der alten Stufe). Nimmt der Wechselrichter beim ersten Schreiben
  einen etwas anderen Wert (z. B. 1.000 statt 1.500 W), gilt das weiter als gesetzt. Grenze: Steht er schon auf so einem
  begrenzten Wert und soll mehr bekommen (z. B. Leistung in der Karte erhöht), bewegt sich nichts – die Automation
  schreibt dann ohne Meldung alle zwei Minuten neu. Ein solches Begrenzen wurde an keiner Anlage beobachtet.
- **Stand der Prüfung:** Wegwerf-Home-Assistant 2026.12.0 und 2024.11.3, Wechselrichter aus Helfern nachgebaut
  (Ziel-Einspeisung behält ihren Wert über das Umschalten, einzelne Schreibbefehle gehen verloren, auf Wunsch nimmt er
  höchstens 1.000 W). Alter Stand 1.44.6 zum Vergleich: Einspeisen vom Parkwert mit verlorenem ersten Befehl → „speist
  1500 W ein“, dann „setzt aus: Zielwert wurde von Hand geändert“, bleibt bei 20 W; Leistung 1.500 → 1.000 W bzw.
  Spitzen kappen Stufe 1 → 2 mit verlorenem Befehl → Logbuch meldet den neuen Wert, der alte bleibt stehen. Neu: in
  allen drei Fällen nach einer Wiederholung der richtige Wert und genau eine Meldung; nimmt der Wechselrichter nur 1.000
  W, bleibt es bei einem Schreibbefehl; Änderung von Hand auf 0 W pausiert wie bisher nach drei Minuten; gehen alle
  Befehle verloren und wird die Stufe ausgeschaltet, steht er wieder auf „Automatisch“ ohne Warnung; Spitzen kappen vom
  Parkwert wie bisher. Die Ablauf-Simulation (35 Abläufe, deutsch und englisch) grün. Nicht an einer echten Anlage
  nachgestellt.

## Akku-Steuerung: Netz-Ladeleistung wird kontrolliert; Laden & Halten meldet nur noch einmal (Akku-Steuerung 0.37.4) · Paket 1.44.6
Nach dem Update: in der Karte Akku-Steuerung **Blueprints aktualisieren**. Kein Neustart nötig.

- **Behoben – „Laden aus Netz“ lud nach einem Modbus-Fehler stundenlang nicht:** Beim Start schreibt die
  Akku-Steuerung erst den Steuermodus, dann die Netz-Ladeleistung. Scheiterte nur das zweite (Modbus-Fehler, etwa weil
  im selben Moment eine andere Automation an den Wechselrichter schrieb), stand er auf „Laden aus Netz“ mit 0 W:
  Akku-Modus und Steuermodus sahen richtig aus, der Akku lud aber nicht, bis die Höchstdauer ablief. Die Prüfung alle
  5 Minuten verglich nur den Steuermodus. Jetzt wird auch die Leistung nach dem Schreiben kontrolliert und bis zu
  dreimal geschrieben; die Prüfung alle 5 Minuten schreibt sie neu, wenn sie bei laufendem Modus auf 0 W oder über der
  eingestellten Leistung steht, und meldet „Akku-Steuerung korrigiert“. Klappt es gar nicht, kommt eine Warnung.
  Weniger als eingestellt bleibt stehen – das setzen „Sanftes Netzladen“ und „Lastspitzen“ absichtlich. Ebenso für
  „Entladen“ (Netz-Entladeleistung).
- **Stand der Prüfung (Akku-Steuerung):** Wegwerf-Home-Assistant 2026.12.0 und 2024.11.3, Wechselrichter aus Helfern
  nachgebaut (Netz-Ladeleistung nach jedem Wechsel des Steuermodus 0 W, einzelne Schreibbefehle gehen verloren). Alter
  Stand 1.44.5 zum Vergleich: geht der eine Schreibbefehl beim Start verloren, bleibt es bei 0 W, ohne Meldung und ohne
  Nachholen – wie in der Nacht zum 10.12. an einer echten Anlage. Neu: ein verlorener Schreibbefehl → nach 20 s 1500 W,
  keine Warnung; alle verloren → eine Warnung, danach schreibt die Prüfung beim nächsten 5-Minuten-Takt 1500 W (Meldung
  „stand auf 0 W“); 800 W (weniger) bleiben ohne Meldung stehen; 3000 W (mehr) → zurück auf 1500 W mit Meldung; Leistung
  1500 → 1000 W mit verlorenem ersten Befehl → 1000 W; fällt der Wechselrichter mitten im Laden von selbst auf „auto“
  zurück, stellt die Prüfung Steuermodus und Leistung im selben Durchgang wieder her, eine Meldung (wie bisher);
  „Automatik“ und „Entladen“ unverändert. Der ganze Durchgang des Ausgleichs-Haltens (nutzt die Akku-Steuerung) grün.
  Nicht an einer echten Anlage nachgestellt; die Netz-Ladeleistung wurde am 10.12. dort von Hand nachgesetzt.
- **Behoben – Laden & Halten meldete ein misslungenes Zurückschreiben der Notstromreserve doppelt:** Lief die Zeit
  „Halten bis“ ab und nahm der Wechselrichter die alte Notstromreserve nicht an, kam die Meldung „Beendet (Zeit
  abgelaufen), aber die Notstromreserve steht noch auf … %“ und zwei Minuten später eine zweite, mit einem zweiten
  Schreibversuch. Ebenso, wenn die Zeit ablief, während Home Assistant neu startete. Ursache: Die Automation schaltet
  nach dem Ende den Schalter selbst aus, und weil ihr Lauf von der Uhrzeit bzw. vom Start ausgelöst war, sah das wie ein
  Ausschalten von Hand aus – das Ende lief ein zweites Mal. Jetzt zählt das
  Ausschalten nur, wenn eine Person ausschaltet oder jemand vor „Halten bis“. Weiter versucht es wie bisher der
  15-Minuten-Takt (Meldung „nachträglich wieder auf … % gestellt“). Am Akku war nichts falsch, nur die Meldung doppelt.
- Gleich geblieben: Ausschalten von Hand (Karte, App), Ausschalten durch eine eigene Automation vor „Halten bis“,
  Stromausfall und der Weg über die Entladesperre. Schaltet eine Automation
  den Schalter erst nach „Halten bis“ aus (etwa Ausgleichs-Halten, wenn Laden & Halten nicht reagiert), stellt der
  15-Minuten-Takt die Reserve zurück.
- **Stand der Prüfung (Laden & Halten):** Wegwerf-Home-Assistant 2026.12.0 und 2024.11.3 (Wechselrichter aus Helfern
  nachgebaut, Notstromreserve nimmt beim Ende nichts an), gezählt im Logbuch und in den Spuren der Automation. Alter
  Stand 1.44.5 zum Vergleich: Zeit abgelaufen → zwei Läufe im Ende, zwei Meldungen (zweite „Beendet (ausgeschaltet),
  aber …“), nach einem Neustart über das Ende hinweg ebenso. Neu: ein Lauf, eine Meldung; der 15-Minuten-Takt stellt die
  Reserve zurück, sobald sie wieder angenommen wird („nachträglich“, eine Meldung). Unverändert grün: Ende nach Zeit mit
  gelungenem Zurückschreiben, Ausschalten von Hand, Ausschalten durch eine fremde Automation mit Zeit-Auslöser vor dem
  Ende, Stromausfall mit misslungenem Zurückschreiben (eine Meldung, schon vorher), Halten über die Entladesperre (Ende
  nach Zeit und Ausschalten) und der ganze Durchgang des Ausgleichs-Haltens. Nicht an einer echten Anlage nachgestellt.

## Modul-Fenster: Zeitschieber bleibt beim ersten Tag wirklich sichtbar (Akku-Zellen 0.33.4) · Paket 1.44.5
Nur die Karte Akku-Zellen ändert sich; Blueprints und Helfer bleiben wie in 1.44.3. Kein Neustart nötig.

- **Behoben – Nachbesserung zu 1.44.4:** Das Fenster rückte beim ersten Tag aus „Letzte 24 h“ nur beim ersten
  Neuzeichnen („lade …“) mit. Danach stand der Zeitschieber Bruchteile eines Pixels unter dem Rand (der Browser
  scrollt in halben Pixeln) und galt deshalb nicht mehr als sichtbar – beim zweiten Neuzeichnen (‹ ▶ ›) rückte das
  Fenster nicht mehr nach, der Schieber stand 13 px unter dem Rand. Jetzt gilt er mit 2 px Spiel noch als sichtbar,
  und es wird auf ganze Pixel aufgerundet.
- **Stand der Prüfung:** Im echten Home Assistant (Reiter „Akku“ der neuen Ansicht, 375 px, nur lesend, neue
  Fassung nur im Browser eingesetzt): 1.44.4 Schieber 13 px unter dem Rand, neu 0 px; ziehen, weiterer Tag,
  „Letzte 24 h“, Kalender auf/zu unverändert. Testseite (Chrome, 375 px) und Safari im iPhone-Simulator mit echtem
  Fingertipp: Schieber bleibt sichtbar. In der Home-Assistant-App selbst nicht nachgestellt.

## Modul-Fenster: Zeitschieber bleibt auch beim ersten Tag sichtbar (Akku-Zellen 0.33.3) · Paket 1.44.4
Nur die Karte Akku-Zellen ändert sich; Blueprints und Helfer bleiben wie in 1.44.3. Kein Neustart nötig.

- **Behoben – Modul-Fenster der Akku-Zellen (auch Reiter „Akku“ der neuen Ansicht): Zeitschieber nach dem ersten
  Tag nicht mehr zu sehen.** Tippte man aus „Letzte 24 h“ heraus auf einen Tag, kamen über dem Verlauf die Zeile
  „lade …“ und danach die Knöpfe ‹ ▶ › dazu und schoben den Zeitschieber nach unten (am Handy 38 px). Stand er unten am
  Rand, war er danach weg – in Safari und der Home-Assistant-App am iPhone. Jetzt rückt das Fenster in diesem Fall so
  weit mit, dass der Schieber sichtbar bleibt (höchstens so weit, dass die Tag-Leiste oben im Bild bleibt). Öffnet man
  den Kalender, bleibt die Tag-Leiste stehen wie bisher. Richtigstellung zu 1.44.3: Dort hieß es, der Schieber bleibe
  auch beim Tag wählen auf dem Pixel – das galt für das Ziehen und den Wechsel zwischen Tagen, nicht für den ersten
  Tag aus „Letzte 24 h“.
- **Stand der Prüfung:** Testseite mit simulierten Daten in Chrome (375 px, Verankerung aus wie Safari), Karte und
  Reiter „Akku“ der neuen Ansicht: erster Tag vom unteren Rand aus – Schieber bleibt sichtbar (alt 0.33.2: 38 px nach
  unten, weg); ziehen, „Letzte 24 h“, weiterer Tag mit Platz darunter (kein Scrollen), Kalender auf/zu, Zelle antippen,
  Verlauf trifft ein – alles bleibt stehen. Safari im iPhone-Simulator mit echtem Fingertipp auf „Gestern“: alt 38 px
  weg, neu 0 px, auch während der Tag lädt. In der Home-Assistant-App selbst nicht nachgestellt.

## Ausgleichs-Halten und Winter-Schonung laufen auch mit frisch angelegtem Merker, Modul-Fenster springt nicht mehr (Akku-Zellen 0.33.2) · Paket 1.44.3
Nach dem Update: in der Karte Akku-Steuerung **Blueprints aktualisieren** (nur wer Ausgleichs-Halten oder
Winter-Schonung nutzt). Kein Neustart nötig.

- **Behoben – Ausgleichs-Halten (seit 1.42.0) und Winter-Schonung (seit 1.26.0) liefen nie, solange ihr Merker noch
  nie beschrieben war:** Ein neu angelegter Merker (`input_text.akku_ausgleich_merker`, `input_text.akku_winter_schonung_merker`)
  hat keinen Wert und steht auf „unknown“. Beide Blueprints warteten darauf, dass der Merker einen Wert hat – geschrieben
  wird er aber nur von ihnen selbst. Weder „Nur beobachten“ noch „Aktiv“ tat deshalb etwas, auch kein Logbuch-Eintrag.
  Jetzt gilt ein Merker ohne Wert wie leer; gewartet wird nur noch, solange der Helfer fehlt oder „nicht verfügbar“ ist.
  Ein `initial` am Helfer wäre keine Lösung: Er würde einen laufenden Durchgang bei jedem Neustart überschreiben.
- **Stand der Prüfung:** Wegwerf-Home-Assistant 2026.12.0 und 2024.11.3: mit frischem Merker zur Startzeit „würde starten“
  im Logbuch (Ausgleichs-Halten) bzw. Zählung begonnen (Winter-Schonung); alter Stand 1.44.2 zum Vergleich: nichts.
  Die bisherigen Abläufe des Ausgleichs-Haltens (beobachten, aussetzen, ganzer Durchgang, verfehlt, Hand, englisch) unverändert grün.
- **Behoben – Modul-Fenster der Akku-Zellen (auch Reiter „Akku“ der neuen Ansicht): Zeitschieber rutschte weg.** Wählte
  man im Modul-Fenster einen Tag, fehlte die Zeile „Min/Max des abgespielten Tags“ zuerst und kam erst beim ersten Ziehen
  am Zeitschieber dazu – alles darunter, auch der Schieber, rückte um ihre Höhe nach unten. Chrome gleicht so etwas aus,
  Safari und die Home-Assistant-App am iPhone nicht: Stand der Schieber unten im Fenster, war er danach weg und die
  Ansicht schien hochzuspringen. Jetzt ist die Zeile sofort da (solange Min/Max noch lädt, hält sie ihren Platz), und
  das Fenster hält beim Neuzeichnen das zuletzt berührte Teil (Zeitschieber, Tag-Leiste, Zellen) selbst an seiner
  Stelle. Dazu: Ein Zeitpunkt ohne Werte des
  Moduls zeigt den nächsten Zeitpunkt mit Werten (mit dessen Uhrzeit), statt das Fenster zu leeren und den Schieber
  zu sperren; ein Modul ohne Werte lässt Schieber und Verlauf bedienbar; die Tag-Leiste wird nicht mehr bei jedem
  Schritt neu gebaut.
- **Stand der Prüfung (Modul-Fenster):** Testseite mit simulierten Daten in Chrome, Handybreite 375 px, Verankerung
  des Browsers abgeschaltet (verhält sich wie Safari): Tag wählen, ziehen, Tag wechseln, „Letzte 24 h“, abspielen und
  dabei scrollen, Zeitpunkte ohne Werte, Modul aus – der Zeitschieber bleibt auf dem Pixel stehen (alte Fassung im
  echten Home Assistant bei 375 px Breite: 47 px Versatz), bleibt bedienbar, Scrollen beim Abspielen geht normal. Keine Fehler in der
  Konsole. Dazu Safari im iPhone-Simulator (WebKit, 430 px breit, die Zeile ist dort einzeilig): alte Fassung schiebt den
  Zeitschieber beim ersten Ziehen um 19 px weg, neue um 0 px. In der Home-Assistant-App selbst nicht nachgestellt.

## Akku-Steuerung: schmale Spalte (Akku-Steuerung 0.37.2) · Paket 1.44.2
Nach dem Update: nichts tun.

- **Behoben – Regler in einer schmalen Spalte:** Stand die Karte schmal (z. B. in einer schmalen Spalte am PC, rund
  220–260 px breit), blieb neben Beschriftung und Wert für die Schiene von „Leistung“, „Ziel-Ladestand“ und „Höchstens“
  kaum Platz (mit C-Rate nur wenige Pixel) – man sah nur den Knopf. Ist die Karte innen schmaler als 270 px (mit C-Rate
  330 px), stehen Beschriftung und Wert jetzt über dem Regler, die Schiene geht über die ganze Breite – wie bei den
  Feineinstellungen. In der schmalen Karte brechen außerdem Titel und Kopfzeile sauber um, die Stufen-Knöpfe
  („Aus / Beobachten / Aktiv“) bleiben in der Karte, Hinweiszeilen setzen ihre Knöpfe unter den Text. Breitere Karten
  (z. B. am Handy, rund 400 px) bleiben, wie sie waren.
- **Stand der Prüfung:** Wegwerf-Home-Assistant 2026.12.0 und 2024.11.3 im Browser, Karte 226, 260 und 400 px breit, mit
  und ohne C-Rate, alte gegen neue Fassung: Schiene bei 226 px 192 px statt 4–18 px, nichts ragt über den Rand, bei
  400 px unverändert; Antippen des Knopfs lässt die Leistung stehen (auch mit der alten Fassung). Keine Fehler in der Konsole.

## Karten erkennen die Begleit-Integration auch unter ihrem künftigen Namen (Akku-Zellen 0.33.1, Akku-Bilanz 0.3.3, Akku-Steuerung 0.37.1, Daten-Import 0.3.3) · Paket 1.44.1
Nach dem Update: nichts tun.

- **Vorbereitung auf die Begleit-Integration 2.0:** Sie heißt dann `fronius_battery_manager` (bisher `byd_hvs_logger`),
  Pfade und Entitäten bleiben sonst gleich. Akku-Zellen (Tagesarchiv, BMS-Log, Abfrageintervall), Akku-Bilanz
  (Tagesarchiv, nutzbare Kapazität), Akku-Steuerung (letzte Kalibrierung) und Daten-Import (Tagesarchiv) nehmen die, die
  geladen ist. Sind beide geladen – nach dem Umstieg bis zum nächsten Neustart von Home Assistant –, gilt die mit
  Entitäten. Mit der jetzigen Begleit-Integration ändert sich nichts.
- **Akku-Bilanz – nutzbare Kapazität:** Der Sensor wird jetzt über die Integration gesucht, nicht mehr nur über die
  deutsche Entitäts-ID. Wer die Begleit-Integration auf Englisch eingerichtet oder den Sensor umbenannt hat, bekommt
  den gemessenen Wert jetzt auch (als Rückfall für kWh je 100 % des Ladestands).
- **Stand der Prüfung:** Wegwerf-Home-Assistant 2026.12.0 im Browser mit der jetzigen Begleit-Integration, mit der
  künftigen (Vorabstand) und beim Umstieg ohne Neustart: Tagesarchiv schreiben und lesen, BMS-Log, Abfrageintervall,
  nutzbare Kapazität, letzte Kalibrierung, keine Anfrage an die jeweils andere; mit der jetzigen auch in 2024.11.3.

## Akku-Steuerung: Hinweis bei doppelten Automationen (Akku-Steuerung 0.37.0) · Paket 1.44.0
Nach dem Update: nichts tun. Zeigt die Karte den neuen Hinweis, eine der genannten Automationen ausschalten oder löschen.

- **Neu – zwei Automationen für dieselbe Funktion:** Sind zwei oder mehr Automationen aus demselben Blueprint des Pakets
  eingeschaltet und hängen am selben Helfer, schalten sie dasselbe doppelt (zum Beispiel eine vom Einrichtungs-Assistenten
  und eine von Hand angelegte Akku-Steuerung). Die Karte sagt das jetzt (nur Admins):
  - **Akku-Steuerung und Laden & Halten:** Zeile „Akku-Steuerung: 2 Automationen sind gleichzeitig an (…) und schalten
    dasselbe doppelt“ mit dem Knopf **Automationen** (öffnet die Liste in Home Assistant) und ✕ (blendet aus, bis eine
    weitere dazukommt). Gezählt wird am Modus- bzw. Laden-&-Halten-Helfer: Eine zweite Akku-Steuerung für einen zweiten
    Wechselrichter mit eigenem Helfer zählt nicht.
  - **Funktionen mit Stufe** (Lade-Bremse, Zeitplan, Vollladen …): statt „bereit“ steht „Mehrere Automationen an –
    schalten doppelt“, der Hinweis auf der Seite „Steuerung“ nennt die Automationen. Auf „Aus“ bleibt alles wie bisher.
- **Stand der Prüfung:** Wegwerf-Home-Assistant 2026.12.0 im Browser: Akku-Steuerung vom Assistenten und von Hand, eine
  dritte an einem zweiten Modus-Helfer (zählt nicht), Lade-Bremse doppelt – Zeile, Statuszeile, Hinweis auf der Seite,
  Knopf zur Liste, ausschalten → weg, ✕ bleibt nach Neuladen, eine dritte → erscheint wieder; keine Fehler in der Konsole.
  Ebenso in 2024.11.3. Einrichtungs-Assistent und „Keine Automation“ (B-063) wie vorher.

## Akku-Steuerung: Ziel-Ladestand neuer Helfer (Akku-Steuerung 0.36.1) · Paket 1.43.3
Nach dem Update: nichts tun. Nur wer die Helfer schon angelegt hat (Karte oder Datei) und den Ziel-Ladestand nie verstellt
hat: ihn einmal einstellen, z. B. auf 100 %.

- **Behoben – „Laden aus Netz“ endete gleich wieder bei frisch angelegten Helfern:** Der Helfer „Akku Ziel-Ladestand“
  hat keine Vorgabe, Home Assistant setzt einen neuen deshalb auf den kleinsten Wert 10 %. Lag der Ladestand darüber,
  war das Ziel schon erreicht, und die Automation stellte gleich wieder auf „Automatik“. In der Karte selbst war
  „Starten“ dann gesperrt (mit Hinweis), über andere Wege nicht. „Helfer anlegen“ setzt den Ziel-Ladestand jetzt nach
  dem Anlegen einmal auf 100 % – als Wert, nicht als Vorgabe, er bleibt also auch nach einem Neustart, was man
  einstellt. Kennt Home Assistant noch einen alten Wert über 10 % (Helfer kurz vorher entfernt), bleibt der. Für die
  Helfer-Datei steht der Hinweis in der Einbau-Anleitung der Akku-Steuerung. Für „Entladen“ (Ziel unter dem Ladestand)
  muss das Ziel wie bisher vor dem Start eingestellt werden – die Karte sperrt „Starten“ sonst. Von selbst startet
  nichts mit diesem Wert: Vollladen, Zeitplan, Winter-Schonung und Ausgleichs-Halten setzen ihr eigenes Ziel.
- **Stand der Prüfung:** Wegwerf-Home-Assistant 2026.12.0 und 2024.11.3: alle 58 Helfer angelegt, Ziel-Ladestand 100 %,
  auch nach Neustart, kein „initial“ im Speicher; entfernt bei 70 % und neu angelegt → 70 %; entfernt bei 10 % → 100 %;
  außer dem einen Setzen kein weiterer Dienst-Aufruf beim Anlegen.

## Daten-Import: Temperaturen bei mehreren Türmen (Daten-Import 0.3.2) · Paket 1.43.2
Nach dem Update: nichts tun. Wer schon Logger-Tage mit mehreren Türmen importiert hat: diesen Import auf der Karte
„Rückgängig machen“ und neu importieren (gilt auch für 1.43.1).

- **Behoben – Temperaturen bei importierten Tagen mit mehreren Türmen:** Im Tagesarchiv waren tiefste und höchste
  Temperatur bei Tagen aus Logger-Dateien die von Turm 1. Karte Daten-Import 0.3.2 und Skript `byd_log_import.py` 1.1.2
  nehmen jetzt die tiefste bzw. höchste aller Türme (wie die Statistik schon bisher); fehlt bei einem Turm der Wert,
  bleibt der Punkt leer. Mit einem Turm ändert sich nichts.
- **Bekannt, nicht geändert:** Die Akkuspannung importierter Tage mit mehreren Türmen ist weiter die von Turm 1. Welche
  Spannung die Anlage selbst meldet, steht nicht im Log. An echten Tageslogs einer Anlage mit 2 Türmen weichen die Türme
  nur dann mehr als 2 V voneinander ab, wenn einer vom Bus abgekoppelt ist (bis 13 V). Die Leistung ist richtig: Sie
  steht in jeder BMS-Datei gleich und gilt für die ganze Anlage.
- **Stand der Prüfung:** künstliche Logger-Dateien (2 Türme, Temperaturen laufen gegeneinander, zeitweise leer): Karte und
  Skript gleich, unabhängig nachgerechnet, alles außer den Temperaturen wie 1.43.1, ein Turm Byte für Byte wie vorher; im
  Wegwerf-Home-Assistant 2026.12.0 mit der Begleit-Integration 1.1.0 angenommen und gleich zurückgelesen, auch mit leeren
  Temperaturen.

## Daten-Import: Dezimalkomma im Skript, Ladestand bei mehreren Türmen (Daten-Import 0.3.1) · Paket 1.43.1
Nach dem Update: nichts tun. Wer schon Logger-Tage mit mehreren Türmen importiert hat und die Ladestand-Linie richtig
haben will: diesen Import auf der Karte „Rückgängig machen“ und neu importieren.

- **Behoben – Skript liest Dezimalkomma:** `importer/byd_log_import.py` 1.1.1 liest Tageslogs mit Dezimalkomma (BYD-Logger
  auf deutschem Windows) wie solche mit Punkt. Bis 1.1.0 fiel dabei jede Zeile weg – das Skript fand weder Stundenwerte
  noch Archivtage. Die Karte Daten-Import konnte das schon.
- **Behoben – Ladestand des ganzen Akkus bei importierten Tagen mit mehreren Türmen:** Im Tagesarchiv war die grüne
  Ladestand-Linie bei Tagen aus Logger-Dateien der Ladestand von Turm 1 (im Log steht je BMS nur der Ladestand seines
  Turms, den Wert der BMU schreibt der BYD-Logger nicht mit). Karte Daten-Import 0.3.1 und Skript 1.1.1 rechnen jetzt das
  Mittel der Türme nach Modulzahl, auf eine Kommastelle; fehlt bei einem Turm der Wert, bleibt der Punkt leer. Das gilt auch für den Ladestand-Bereich im Kalender
  („Ladestand a–b %“) und die Suche nach dem letzten Vollladen bei „Modul nachrüsten“. Mit einem Turm ändert sich
  nichts. Schon importierte Tage bleiben, wie sie sind (siehe oben).
- **Stand der Prüfung:** künstliche Logger-Dateien: Komma und Punkt liefern im Skript dieselben Archivdateien und
  Stundenwerte (1 und 2 Türme), 1.1.0 las aus den Komma-Dateien nichts; 2 Türme mit 3 und 1 Modul (404 Fälle, in denen
  auf ,5 gerundet wird, 15 Zeilen ohne Ladestand bei einem Turm): Karte und Skript gleich, unabhängig nachgerechnet; alles
  außer dem Ladestand wie vorher; ein Turm Byte für Byte wie vorher. Im Wegwerf-Home-Assistant 2026.12.0 mit der
  Begleit-Integration 1.1.0: Tage mit 0.3.0 importiert, ohne „Rückgängig“ schreibt 0.3.1 sie nicht noch einmal, nach dem
  Löschen der Tage (wie „Rückgängig machen“) steht der neue Ladestand im Archiv, leere Punkte werden angenommen. An echten
  Tageslogs einer Anlage mit 2 Türmen (nur lokal): Komma-Logs gelesen, die Türme liegen bis 2,4 Punkte auseinander. Nicht
  geprüft: „Rückgängig machen“ über die Oberfläche der Karte (nur der Archivteil davon), der Vergleich mit dem Wert der
  BMU an einer echten Anlage.

## Karten ohne YAML einstellen (Akku-Zellen 0.33.0, Akku-Steuerung 0.36.0, PV-Auswertung Neo 0.11.0, Dashboard 0.4.0) · Paket 1.43.0
Kein Neustart, keine Blueprints aktualisieren nötig. Das Formular gibt es ab Home Assistant 2024.11; ältere zeigen weiter YAML.

- **Neu – Formular im Karten-Editor:** „Karte bearbeiten“ zeigt für drei Karten ein Formular statt nur YAML, ebenso
  „Dashboard bearbeiten“ beim Dashboard „BYD Akku“:
  - **Akku-Zellen** (auch der Reiter „Akku“ der neuen Ansicht): Überschrift, beobachtete Zellen, Trend (Sensor, Tage),
    Gelb- und Rot-Schwelle, Startwerte für Skala, Min/Max und Ausgleich, Modul-SOC, Wiedergabe-Leiste, Akku-Info; unter
    „Weitere Einstellungen“ Sprache, Zähler für „rein / raus“, Vorzeichen der Leistung, Tage im HA-Verlauf, Anfang der
    Entitäts-IDs.
  - **Akku-Steuerung** (auch der Reiter „Steuerung“): Ansicht (ausführlich, kompakt, Seite „Steuerung“, nur „Jetzt“),
    Sprache, Nennkapazität, wer bedienen darf und welche Teile erscheinen (Lade-Bremse mit Kalibrierhilfe, Entlade-Bremse
    und Sanftem Netzladen, Laden & Halten, Zeitplan, Vollladen, Reserve nachführen, Lastspitzen, Einspeisen,
    Winter-Schonung, Ausgleichs-Halten, Eigenverbrauch, Rückblick); dazu C-Rate, Uhrzeit-Schätzung und die Hinweise
    „Blueprints aktualisieren“ und „Einrichtung“.
  - **Alles in einer Ansicht** (Reiter Neo): welche Reiter (neue kommen an ihren üblichen Platz), welcher beim ersten
    Öffnen, Trend-Sensor im Reiter „Akku“, Sprache. „Steuerung“ ankreuzen trägt den Reiter ein wie „Karte hinzufügen“:
    mit `control:` im Akku übernimmt er dessen Einstellungen, sonst kommen die Helfer der Akku-Steuerung hinein.
  - **Dashboard „BYD Akku“** (Stift oben rechts): Titel, Reiter beim Öffnen (nur die, die es gibt), „Mit Akku-Steuerung“ (aus =
    `steuerung: false`) und Nachkommastellen des Ladestands. `akku.control` und eigene Reiter bleiben YAML.
- **Schreibt nur, was man ändert:** Alles andere in der YAML (Entitäten, eigene Helfer, Farben, Feineinstellungen, die
  Einstellungen der Reiter) bleibt, wie es ist. Ein Teil mit eigenen Helfern behält sie beim Aus- und wieder Einschalten.
- **Sonderfälle bleiben YAML:** Was das Formular nicht zeigen kann (z. B. feste Skala `scale: [3.0, 3.5]`, Reiter mit
  fremden Karten oder doppelt), meldet Home Assistant als „Visueller Editor wird nicht unterstützt“ mit dem Grund; die
  YAML geht wie bisher.
- Beschriftungen in allen 12 Sprachen, in der Sprache von Home Assistant.
- **Doku:** README, Anleitung/Guide (Karte einbauen, „Was erscheint wann“, Dashboard „BYD Akku“, Fehlersuche), PV-Karten,
  Fronius-Anleitung.
- **Stand der Prüfung:** im echten Browser mit Wegwerf-Home-Assistant 2024.11.3, 2025.8.0 und 2026.12.0: Das Formular
  erscheint (Karten und Dashboard); Ändern und Speichern ergibt dieselbe YAML wie von Hand (gespeicherte Konfiguration zurückgelesen, auch
  verschachtelte Werte, Zahlen und unbekannte Schlüssel); geleerte Felder verschwinden aus der YAML; Sonderfälle zeigen
  YAML mit Grund; das Dashboard baut sich nach dem Speichern gleich mit den neuen Einstellungen. 65 Prüfungen der
  Umrechnung ohne Browser. Die Prüfstände „Keine Automation“, „Einrichtung“ und
  „Dashboard ohne Helfer“ mit den neuen Karten grün. **Nicht geprüft:** Home Assistant vor 2024.11 (dort YAML erwartet);
  die Companion-App.

## Ausgleichs-Halten: Akku einmal ins Ausgleichsfenster fahren und dort halten (Akku-Steuerung 0.35.0) · Paket 1.42.0
Kein Neustart nötig. Zwei neue Helfer (in der Karte „Helfer anlegen“ oder aus der Helfer-Datei), ein neuer Blueprint (nur
wer ihn nutzen will, legt eine Automation daraus an). „Blueprints aktualisieren“ nur für den Wochenbericht nötig.

- **Neu – Ausgleichs-Halten** (Blueprint `fronius_akku_ausgleich.yaml`, englisch `…_en.yaml`, braucht Laden & Halten): für
  einen Turm, in dem ein Modul der Ladung hinterherhinkt. Das BMS gleicht nur aus, wenn die Zellen weit genug
  auseinanderstehen und die tiefste nicht zu tief liegt – im Winter steht der Akku meist fast leer, dort gleicht es nicht
  aus. Zur Startzeit (Standard 17:00) und nur unter 45 % startet die Automation Laden & Halten auf 80 %, senkt dort das
  Ziel auf 70 % (das Haus entlädt hinein) und hält bis zur Endzeit (Standard 12:00 am nächsten Tag). Danach steht das Ziel
  wie vorher und die Stufe auf „Nur beobachten“: ein Durchgang je „Aktiv“. Nach dem Anlegen steht sie auf „Aus“.
- **Prüft nach Zellspannung:** 20 Minuten nach dem Erreichen des Fensters muss die tiefste Zelle über 3,21 V liegen und
  die Spreizung mindestens 25 mV betragen, sonst endet der Durchgang („Fenster verfehlt“ – ein gesunder Akku endet damit
  sofort). Bleibt die Spreizung 45 Minuten unter 20 mV, ist ausgeglichen. Alle Grenzen sind Eingaben der Automation.
- **Setzt aus oder bricht ab:** wie die Winter-Schonung (Laden & Halten läuft schon, Akku-Modus, Stromausfall,
  Kalibrierhilfe, Vollladen fällig), dazu, wenn Laden & Halten in der Karte „über die Entladesperre“ hält oder „nicht aus
  dem Netz lädt“ (dann entlädt der Akku nicht ins Fenster). Bricht ab bei einer Zelle über 3,65 V, Ladestand über 85 %,
  tiefster Zelle unter 3,20 V im Halten oder wenn Laden & Halten nach 6 Stunden noch nicht oben hält. Ändert jemand Ziel
  oder „Halten bis“, hält sie sich heraus und stellt nichts zurück.
- **Schreibt nie selbst in den Wechselrichter:** Laden und Halten übernehmen Akku-Steuerung und Laden & Halten. Endet
  Laden & Halten 10 Minuten nach „Halten bis“ nicht (etwa weil seine Automation fehlt), schaltet sie den Schalter aus.
- **Karte (Akku-Steuerung 0.35.0):** Ausgleichs-Halten steht unter „Zellschutz“, sobald der Helfer
  `input_select.akku_ausgleich` existiert (`balance: false` blendet es aus). Der Status sagt, in welchem Abschnitt der
  Durchgang steht (lädt, senkt, im Fenster, gleicht aus) und wie der letzte endete. Fehlt die Automation „Laden & Halten“,
  steht dort „Keine Automation – schaltet nichts“. Kompaktansicht und Seite „Steuerung“ (mit Abhängigkeiten) kennen es;
  läuft Laden & Halten für das Ausgleichs-Halten, nennt die Seite das oben bei „Jetzt“.
- **Helfer:** `input_select.akku_ausgleich` (Stufe) und `input_text.akku_ausgleich_merker` (Merker, bis 255 Zeichen) in
  der Helfer-Datei und in „Helfer anlegen“ – jetzt 58 Helfer.
- **Wochenbericht:** Die Stufe des Ausgleichs-Haltens steht in der Standardliste der beobachteten Stufen (nach „Blueprints
  aktualisieren“; wer die Liste selbst gesetzt hat, ergänzt sie).
- **Doku:** README, Fronius-Anleitung (neuer Abschnitt, Voraussetzungen, Einrichtung, Test, Karten-Einstellungen),
  Anleitung/Guide (Blueprint-Liste, Karte), Bild 36 neu (Blueprints aktualisieren), Bild 37 neu (58 Helfer).
- **Stand der Prüfung:** 26 Abläufe in der Simulation (`dev/akku-steuerung/test_ausgleich.py`), deutsch und englisch, mit
  dem echten Blueprint „Laden & Halten“. Im Wegwerf-Home-Assistant 2026.12.0 und 2024.11.3 (Wechselrichter und
  Zell-Sensoren nachgebaut, Wartezeiten über den Merker abgekürzt): „Nur beobachten“ schreibt nur ins
  Logbuch; Aussetzen bei „Halten über Entladesperre“; ein ganzer Durchgang mit Akku-Steuerung und Laden & Halten (laden,
  oben halten, senken, Notstromreserve folgt auf 70 %, Fenster, geprüft, ausgeglichen, Ziel/Reserve/Stufe zurück);
  „Fenster verfehlt“; Ziel von Hand geändert (hält sich heraus); ohne Automation „Laden & Halten“ (Schalter nach 10 min
  aus); der englische Blueprint mit Beobachten und Start bis zum Senken; Merker höchstens 111 Zeichen, keine Fehler im
  Protokoll. „Helfer anlegen“ legt alle 58 Helfer an (Merker mit 255 Zeichen). Die Prüfstände „Keine Automation“,
  „Einrichtung“ und „Dashboard ohne Helfer“ mit der neuen Karte wieder grün. Karte auf der Testseite in allen Zuständen,
  deutsch und englisch. **Nicht geprüft:** an einer echten Anlage; ob und wie viel das BMS im Fenster wirklich ausgleicht
  (die Grenzen stammen aus den Logs einer Firmware); die Endzeit am nächsten Mittag (nur in der Simulation); die
  Companion-App.

## Ladestand und Link-Spannung je Turm auch im Tagesarchiv (Akku-Zellen 0.32.0, Daten-Import 0.3.0) · Paket 1.41.0
Kein Neustart, keine Blueprints aktualisieren nötig. Für den nächtlichen Lauf: Begleit-Integration 1.1.0.

- **Neu – Tag abspielen je Turm auch für ältere Tage:** Bei mehreren Türmen schreibt das Tagesarchiv jetzt auch den
  Ladestand und die Link-Spannung je Turm (Begleit-Integration 1.1.0 bzw. Archiv-Skript `archiv/akku_archiv.py` 1.8.0,
  aus `tower_<t>_soc_diagnosis` und `tower_<t>_output_voltage`). Die Karte Akku-Zellen 0.32.0 zeigt damit beim Abspielen
  auch Tage, die nicht mehr im HA-Verlauf sind, mit Ladestand-Linie je Turm, Link-Spannung und „getrennt“. Das gilt für
  Tage, die ab dem Update geschrieben werden; schon archivierte Tage bleiben, wie sie sind.
- **Neu – Daten-Import je Turm:** Die Karte Daten-Import 0.3.0 und das Skript `importer/byd_log_import.py` 1.1.0 nehmen
  aus den Tageslogs des BYD-Loggers den Ladestand je Turm (Spalte SOC in `…_BMSn.log`) und die Link-Spannung (Spalte
  Ulink in `…_BMSn_SEC.log`) mit ins Archiv. Die Karte schickt diese Werte nur an die Begleit-Integration ab 1.1.0;
  eine ältere bekommt die Tage wie bisher (sonst würde sie den ganzen Import ablehnen).
- **Ein Turm unverändert:** Archiv, Import und Karte schreiben bzw. zeigen bei einem Turm genau dasselbe wie bisher
  (Archivdateien Byte für Byte gleich).
- **Doku:** Anleitung/Guide (Tag abspielen), README.
- **Stand der Prüfung:** Archiv aus nachgebauten HA-Datenbanken mit 2 und 3 Türmen (unkenntliche Testdaten): jeder Wert
  je Turm wie der Sensor zum Zeitpunkt der Zeile, Skript und Integration Byte für Byte gleich, ohne die Sensoren je Turm
  keine neuen Listen, Logger-Zeilen vor dem ersten HA-Wert behalten ihre Werte; Archiv passt zu den Tageslogs desselben
  Tages. Import mit künstlichen Logger-Dateien: Karte (Komma und Punkt) und Skript (Punkt – Dezimalkomma liest das
  Skript weiterhin nicht) liefern dieselben Werte, mit einem Turm dieselben Dateien wie vorher. An echten Tageslogs einer Anlage mit 2 Türmen nachgerechnet (nur lokal): Turm 2 nur
  in der Zeit „getrennt“, in der er voll war. Im Wegwerf-Home-Assistant 2026.12.0 mit der Begleit-Integration 1.1.0:
  Tage mit 2 Türmen angenommen, unverändert zurückgelesen, falsche Länge abgelehnt. Akku-Zellen auf der Testseite mit
  einem künstlichen Archiv (3 Türme): Linien je Turm, „getrennt“, Übergang Archiv → HA-Verlauf ohne Lücke; mit einem
  Turm wie bisher. Nicht geprüft: an einer echten Anlage mit mehreren Türmen über Nacht; der nächtliche Lauf mit mehreren
  Türmen in einem echten Home Assistant (nur ohne HA mit nachgebauter Datenbank) und mit MariaDB/PostgreSQL; die neue
  Daten-Import-Karte gegen Integration 1.0.1 nur als Einzeltest; die Companion-App.
- **Bekannt, nicht geändert:** Bei importierten Logger-Tagen mit mehreren Türmen ist die grüne Ladestand-Linie der
  Ladestand von Turm 1 (im Log steht kein Wert für den ganzen Akku) – sie liegt darum genau auf der Linie „Turm 1“.

## Link-Spannung und Ladestand je Turm, „Keine Automation“ (Akku-Zellen 0.31.0, Akku-Steuerung 0.34.0) · Paket 1.40.0
Kein Neustart, keine Blueprints aktualisieren nötig.

- **Neu – Anzeige je Turm (Akku-Zellen 0.31.0, nur bei mehreren Türmen):** Der Turm-Kopf zeigt die Spannung am Link
  (Sensor `tower_<t>_output_voltage` von byd_hvs). Hat ein Turm unter 50 V am Link, ein anderer aber Spannung, steht
  gelb „getrennt“: Der Turm hat sich vom Bus abgekoppelt (etwa weil er voll ist) und lädt und entlädt gerade nicht. Mit
  einem Turm steht das nie da (dort hat der Link auch in Ruhe bei leerem Akku 0 V).
- **Neu – Tag abspielen je Turm:** Für Tage aus dem HA-Verlauf zeigen Turm-Kopf, Module und Detailansicht den
  Ladestand und die Link-Spannung des Turms zum gewählten Zeitpunkt (bisher den Ladestand des ganzen Akkus). Die
  Tagesgrafik hat je Turm eine gestrichelte Ladestand-Linie. Aus dem Tagesarchiv (ältere Tage) gibt es das noch nicht.
- **Nicht umgesetzt – „Ladung frei/gesperrt“ je Turm:** byd_hvs liefert dafür keinen Wert (der Turm-Status ist nur
  „00“/„No Error“), und die Logs des BYD-Loggers haben auch keine Spalte dafür.
- **Neu – „Keine Automation – schaltet nichts“ (Akku-Steuerung 0.34.0, für Admins):** Die Stufe einer Funktion schaltet
  nur zusammen mit ihrer Automation. Gibt es zu Zeitplan, Vollladen, Reserve nachführen, Lade-Bremse, Sanftem
  Netzladen, Entlade-Bremse, Kalibrierhilfe, Lastspitzen, Einspeisen oder Winter-Schonung keine Automation aus dem
  Blueprint der Funktion, steht statt „bereit“ (oder „zählt ab jetzt“) gelb „Keine Automation – schaltet nichts“, dazu
  ein Hinweis mit dem Weg zum Anlegen. Ebenso „Automation ist aus“ und „nicht verfügbar“. Eine selbst geschriebene
  oder übernommene Automation am Stufen-Helfer zählt auch (nicht aber eine aus einem anderen Blueprint des Pakets, etwa
  dem Wochenbericht). In der Kompaktansicht zeigt der Chip der Funktion dann „⚠ Keine Automation“. Auf „Aus“ und ohne
  Admin-Recht bleibt alles wie bisher. Die Karte fragt dafür alle 10 Minuten und sofort, wenn Automationen dazukommen
  oder wegfallen.
- **Doku:** Anleitung/Guide (Karte lesen, Tag abspielen, eigene Seite „Steuerung“), README, Bilder 09 und 11 neu.
- **Stand der Prüfung:** Akku-Zellen auf der Testseite mit simuliertem Akku (2 und 3 Türme, ein Turm trennt sich vom
  Link): Link, „getrennt“, Ladestand je Turm beim Abspielen, Linien und Legende; mit einem Turm gleiche Ausgabe wie 0.30.0
  (Markup-Vergleich). Die Regel „getrennt“ an echten Tageslogs einer Anlage mit 2 Türmen nachgerechnet: getrennt nur in
  der Zeit, in der ein Turm voll war. Akku-Steuerung auf der Testseite (fehlt, aus, nicht verfügbar, selbst geschrieben,
  alle da, kein Admin, Stufe „Aus“, Seite, klassische und Kompaktansicht, Deutsch und Englisch) und am Prüfstand mit
  echtem Home Assistant 2026.12.0, 2026.11.3, 2025.8.0 und 2024.11.3 (je 21 Prüfungen grün, auch: eine Automation aus
  dem Wochenbericht verdeckt keine fehlende; Wechselrichter-Nachbau nicht beschrieben). Im eigenen HA nur gelesen: alle
  zehn Funktionen werden gefunden, nichts würde als fehlend gemeldet. **Die Anzeige je Turm ist nur auf der Testseite
  geprüft, nicht in einem echten Home Assistant mit mehreren Türmen; beides nicht in der Companion-App.**

## „Helfer anlegen“ bleibt offen, neue Helfer in einer Kategorie (Akku-Steuerung 0.33.0, Dashboard „BYD Akku“ 0.3.1) · Paket 1.39.0
Kein Neustart, keine Blueprints aktualisieren nötig.

- **Behoben – Fenster „Helfer anlegen“ verschwand im Dashboard „BYD Akku“:** Home Assistant baut ein Dashboard aus
  einer Strategie neu, wenn neue Entitäten es ändern (ab HA 2026.4), ab HA 2026.7 bei jeder neuen Entität, und ersetzt
  dabei alle Karten. Jeder angelegte Helfer ist eine neue Entität, also verschwand das Fenster mitten im Anlegen,
  während die alte Karte unsichtbar weiterlegte. Ein Neuladen der Seite brach es ab. Dasselbe galt für „Einrichtung“.
  - Dashboard 0.3.1 (ab HA 2026.7): neu gebaut wird nur noch, wenn sich das Dashboard dadurch ändert, und nie,
    solange „Helfer anlegen“ oder „Einrichtung“ offen ist oder „Blueprints aktualisieren“ läuft. Nach dem Schließen
    holt HA den Neubau mit der nächsten Änderung nach.
  - Akku-Steuerung 0.33.0 (alle HA-Versionen): Wird die Karte trotzdem ersetzt, übernimmt die neue Karte das offene
    Fenster der alten und zeigt den Fortschritt weiter.
- **Neu – Kategorie „BYD Akku“:** „Helfer anlegen“ legt die neuen Helfer in die Kategorie „BYD Akku“ (in der Sprache
  der Karte), unter Einstellungen → Geräte & Dienste → Helfer stehen sie dann beisammen. Stehen schon Helfer des
  Pakets in einer Kategorie (auch umbenannt), kommen die neuen dorthin; eine vorhandene Kategorie „BYD Akku“ wird
  genommen, sonst angelegt. Das Fenster sagt es vorher und nennt im Ergebnis die Kategorie, wie sie heißt. Klappt das
  Zuordnen nicht, sind die Helfer trotzdem angelegt, nur ohne Kategorie (dann steht im Ergebnis nichts davon).
  Helfer, die es schon gibt, bleiben, wo sie sind.
- **Doku:** Anleitung/Guide („Helfer anlegen in der Karte“, Punkt 4), README, Bild 37 neu.
- **Stand der Prüfung:** Prüfstand mit echtem Home Assistant 2026.12.0, 2026.11.3, 2025.8.0 und 2024.11.3
  (Wegwerf-Container, Dashboard „BYD Akku“ ohne Helfer, Wechselrichter nachgebildet), je 49–50 Prüfungen grün: Fenster
  „Helfer anlegen“ beim Anlegen aller 56 Helfer lückenlos offen und 5 s danach noch offen, Kategorie neu, umbenannt,
  per Name gefunden und Zuordnen gesperrt (Helfer trotzdem da); „Einrichtung“ legt beide Automationen an, Fenster
  bleibt. Gegenprobe auf 2026.12.0: mit den Karten von 1.38.0 verschwindet das Fenster (711× nicht gefunden); mit
  dem alten Dashboard und der neuen Akku-Steuerung wird die Karte ersetzt, die neue übernimmt das Fenster (0× weg).
  Auf 2025.8.0 und 2024.11.3 trat der Fehler auch mit den alten Karten nicht auf (dort zeigt HA nur einen Hinweis
  „neu laden?“). HA 2026.4 bis 2026.10 nur im Quelltext nachgelesen, nicht geprüft. **Nicht in einem echten Home
  Assistant mit Anlage geprüft, nicht in der Companion-App.**

## Laden & Halten: am Ziel direkt „Entladen sperren“, Vollladen nachts oder tagsüber (Akku-Steuerung 0.32.0) · Paket 1.38.0
**Nach dem Update: Blueprints aktualisieren drücken** (neu sind die Blueprints „Akku-Steuerung“ und
„Vollladen-Wächter“). Mit der Begleit-Integration 1.0.1: **HA neu starten**.

- **Neu – kein kurzes Entladen mehr zwischen Laden und Halten:** Hält Laden & Halten über die Entladesperre, stellte die
  Akku-Steuerung am Ende von „Laden aus Netz“ den Wechselrichter bisher erst auf `auto` (3 s später „Raten
  zurücksetzen“), und Laden & Halten setzte die Sperre frühestens 20 s danach. In dieser Zeit entlud der Akku ins Haus.
  Jetzt schreibt die Akku-Steuerung in diesem Fall direkt `block_discharging` und stellt erst danach den Akku-Modus auf
  „Automatik“; `auto` und die Zusatz-Aktionen entfallen. Laden & Halten (unverändert) schreibt die Sperre noch einmal,
  was nichts ändert, und meldet „Hält … (Entladen gesperrt)“ wie bisher.
  - Gilt, wenn der Schalter „Laden & Halten“ und der Merker `input_boolean.akku_halten_sperre_eingriff` an sind, die
    Lade-Bremse nicht eingreift und der Steuermodus `block_discharging` kennt – am Ziel, nach der Höchstdauer und nach
    einem Neustart. Sonst, auch beim Halten über die Notstromreserve, wie bisher über `auto`.
  - Lässt sich die Sperre nicht setzen (3 Versuche, bis etwa 1 Minute), geht es wie bisher über `auto`, und Laden &
    Halten sperrt danach selbst. Endet Laden & Halten währenddessen, hört die Akku-Steuerung auf und schreibt `auto`.
  - Neue Eingaben der Akku-Steuerung unter „Laden & Halten (optional)“ (Schalter, Merker, Merker der Lade-Bremse,
    Option): Die Vorgaben passen zu den Helfern des Pakets, an der Automation ist nichts einzutragen. Hat die Karte
    andere Helfer eingestellt, trägt der Einrichtungs-Assistent sie auch in der Akku-Steuerung ein.
  - Meldung am Ende: „… zurück auf Automatik, das Entladen bleibt für Laden & Halten gesperrt.“, im Logbuch
    „Steuermodus direkt auf „block_discharging“ gestellt (ohne Umweg über „auto“)“.
- **Neu – Vollladen „Nachts / Tagsüber“** (Akku-Steuerung 0.32.0): Schalter in der Karte, Abschnitt „Vollladen“.
  „Nachts“ stellt die Prüfzeit auf 01:00, „Tagsüber“ auf 30 Minuten nach dem Ende der Kalibrierhilfe (Standard 10:30;
  frühestens 10:30, spätestens 17:00). So kommen Kalibrierhilfe (nachts tief) und Vollladen am selben Tag zum Zug.
  - Der Schalter schreibt die Prüfzeit in die Feineinstellungen (`input_text.akku_vollladen_werte`, Feld `u`).
    Wächter, Zeitplan und Winter-Schonung lesen sie dort schon, an den Automationen ist nichts zu ändern.
  - Die Karte zeigt die Uhrzeit („lädt um 10:30“, „Vollladen fällig (lädt um 10:30)“). Der Knopf heißt jetzt „Nächste
    Ladung aussetzen“ (vorher „Diese Nacht aussetzen“), er setzt wie bisher genau eine Prüfzeit aus.
  - Ohne den Helfer der Feineinstellungen oder ohne Admin-Rechte gibt es den Schalter nicht.
  - Vollladen-Wächter: nur Texte (Beschreibung, Vorankündigung „Wenn bis dahin genug Sonne kommt …“).
  - **Netzladen am Tag, während PV erzeugt, ist an keiner Anlage getestet.** Beim ersten Mal dabei sein.
- **Akku-Steuerung 0.32.0** (Karte): Schalter „Nachts / Tagsüber“ (oben), neuer Stand der Blueprints für
  „Blueprints aktualisieren“. Findet die Karte für die Feineinstellungen keine Automation, sagt sie jetzt, was zu tun
  ist: erst eine Automation aus dem Blueprint anlegen, gibt es sie schon, „Blueprints aktualisieren“ antippen (vorher:
  „Keine passende Automation gefunden“).
- **Begleit-Integration 1.0.1** (kein Muss): Sind in byd_hvs die Sensoren „Modules“ oder „Towers“ deaktiviert, waren
  die vier Kennzahl-Sensoren „nicht verfügbar“ (Module je Turm = 0). Jetzt zählt die Integration Türme und Module an
  den Modul-Sensoren ab (deaktivierte Module zählen mit, die 90-%-Prüfung bleibt; ohne „Module Cell Count“ ist das
  größte Modul das Maß). Neuer Hinweis unter „Reparaturen“: „Sensoren für Türme oder Module sind deaktiviert“ –
  Zell-Warnung (Name der schwächsten Zelle), Akku-Steuerung (Nennkapazität ohne `capacity_kwh`) und die Vorlagen aus
  `byd_akku_zellen.yaml` brauchen sie weiter. Diagnose: `kennzahlen.quelle.abgeleitet`, `pruefung.kopf_aus`.
- **Doku:** Fronius-Anleitung DE/EN (Akku-Steuerung, „Halten über Entladesperre“: Ablauf, Zusammenspiel, Test; unter
  „Sicherheit“ neu: nur eine Steuerung über Modbus, also nicht gleichzeitig die Ladeleistungsbegrenzung des
  BYD-Loggers oder die Akku-Steuerung von evcc), README, Anleitung und Guide je ein Satz. Tageslogs mit 2 Türmen: laut
  Rückmeldung passten die Werte eines Tages zu den Dateien des BYD-Loggers (README und Begleit-Integration). „Modules“/„Towers“
  müssen für die Vorlagen aktiv sein (README, `byd_akku_zellen.yaml`, Anleitung/Guide „Trend ist leer“). Vollladen
  „Nachts / Tagsüber“: Fronius-Anleitung (Abschnitt Vollladen-Wächter, Zeitplan, Test), README, Anleitung und Guide.
- **Stand der Prüfung:** Simulation der echten Akku-Steuerung (`test_blueprint.py`, 13 neue Abläufe: direkt sperren,
  jede Ausnahme, Modbus-Aussetzer 5 s und 8 min, Laden & Halten endet mittendrin, Prüfung und Neustart lassen die
  Sperre stehen) und von Laden & Halten mit der neuen Reihenfolge (`test_laden_halten.py`, 13 neue Abläufe, u. a.
  Stromausfall und Ausschalten genau am Ziel). Prüfstand mit echtem Home Assistant 2026.12.0 und 2024.11.3
  (Wegwerf-Container, Wechselrichter nachgebildet, Update von 1.31.1): direkt gesperrt ohne `auto`, auch wenn erst der
  zweite Versuch greift; mit Lade-Bremse wie bisher; je 27/27. Vollladen: `test_vollladen.py` 16/16 DE und EN (neu:
  Prüfzeit 10:30 mit Vorankündigung 07:30 und Aussetzen); Schalter auf der Testseite der Karte (schreibt `u`,
  10:30 bis 17:00, ohne Admin ausgeblendet). **An keiner echten Anlage getestet.**

## Tagesarchiv mit MariaDB und PostgreSQL (Begleit-Integration 1.0.0, Tagesarchiv-Skript 1.7.0) · Paket 1.37.0
**Nach dem Update: nichts tun.** Mit der Begleit-Integration 1.0.0: **HA neu starten**.

- **Neu – Begleit-Integration 1.0.0: Tagesarchiv mit jeder Datenbank von Home Assistant.** Die Integration liest den
  Vortag jetzt über den Recorder von HA – nur lesend, über dessen eigene Verbindung und im Datenbank-Thread des
  Recorders. Damit gehen SQLite, MariaDB/MySQL und PostgreSQL, ohne Passwort und ohne eigenen Treiber. Die Datei der
  Datenbank öffnet sie nicht mehr selbst. Das Archiv bleibt Byte für Byte gleich.
  - Prüfung im Einrichtungsdialog: „Recorder von HA läuft“ statt „HA-Datenbank ist SQLite“.
  - Meldung „Akku-Tagesarchiv fehlgeschlagen“ nur noch, wenn der Recorder nicht läuft oder die Datenbank nicht
    antwortet (höchstens 5 Minuten je Abfrage), statt bei MariaDB/PostgreSQL.
  - Die Diagnose nennt die Art der Datenbank (sqlite, mysql, postgresql), nie ihre Adresse.
  - `render_readme` aus `hacs.json` der Integration entfernt (steht nicht mehr in der Liste von HACS).
- **Tagesarchiv-Skript 1.7.0** (`archiv/akku_archiv.py`): rechnet gleich wie bisher und liest weiter nur SQLite. Neu
  ist nur die Stelle, an der die Begleit-Integration ihre Lese-Verbindung einhängt; wer das Skript nutzt, muss es
  nicht ersetzen.
- **Doku:**
  - README, Anleitung und Guide: Tagesarchiv mit MariaDB/PostgreSQL ab Begleit-Integration 1.0.0, neue Meldung „Der
    Recorder von Home Assistant läuft nicht“ in der Fehlersuche.
  - Fronius: „Fronius Modbus“ (`fronius_modbus`) ist eine eigene Community-Integration, nicht die eingebaute „Fronius“
    (die nur misst) – in den Voraussetzungen und in Schritt 9.
  - Tageslogs mit 2 Türmen: an einer echten Anlage geschrieben, der BYD-Logger lädt sie (Werte-Abgleich offen).

## Dashboard „BYD Akku“ ohne Helfer · Meldungen mit Knöpfen · Kartenauswahl in deiner Sprache · Handy: Erklärungen antippen, Reiterleiste (Akku-Steuerung 0.31.0, PV-Auswertung 0.10.0, Akku-Zellen 0.30.0, Reiter 0.3.0, Daten-Import 0.2.0, Dashboard 0.3.0) · Paket 1.36.0
**Nach dem Update: nichts tun** (Seite neu laden). Mit der Begleit-Integration 0.11.0: **HA neu starten**.

- **Neu – Reiter „Steuerung“ schon vor den Helfern:** Das Dashboard „BYD Akku“ und „Reiter Neo“ über „Karte
  hinzufügen“ bringen den Reiter „Steuerung“ jetzt auch mit, wenn es die Helfer der Akku-Steuerung noch nicht gibt,
  aber schon den Speicher-Steuermodus des Wechselrichters (fronius_modbus).
  - Der Reiter nennt die fehlenden Helfer. Admins tippen auf **Ansehen** und legen sie mit **Anlegen** gleich dort an.
    Andere Benutzer sehen nur den Hinweis, dass ein Admin sie anlegen kann.
  - Die Akku-Karte bleibt dabei ohne `control:`, bis es die Helfer gibt.
  - Ohne fronius_modbus bleibt alles wie bisher.
  - Neue Option im Dashboard: **`steuerung: false`** lässt den Reiter „Steuerung“ und die Bedienung in der Akku-Karte
    weg.
  - `akku: control:` mit nur einem abweichenden Helfer geht jetzt auch ohne die übrigen Helfer: Der Rest kommt vom
    Reiter „Steuerung“ bzw. von dem, was „Karte hinzufügen“ der Akku-Steuerung eintragen würde.
- **Meldungen nennen den Knopf statt Dateien:**
  - „Helfer fehlen“ sagt Admins, dass die Karte sie anlegt, und Nicht-Admins, dass ein Admin das in der Karte kann.
  - „Kein Speicher-Steuermodus“, „taugt nicht als Speicher-Steuermodus“ und „Automation wurde wieder entfernt“ ohne
    Registernamen und YAML.
  - Fehlt `mode_entity` in der Karte, sagt der Fehler in der Sprache des Dashboards, was zu tun ist (Karte über
    „Karte hinzufügen“ neu einfügen).
  - BMS-Log ohne Ereignisliste: sagt, wann sie entsteht; Admins bekommen gleich den Knopf **Jetzt lesen**.
- **Neu – Kartenauswahl in deiner Sprache:** Name und Beschreibung aller Karten in „Karte hinzufügen“ stehen in der
  Sprache des Dashboards (gespeicherte Sprache, sonst Browser, sonst Englisch). Die deutschen Namen bleiben. Auf
  Englisch heißen die Neo-Karten jetzt z. B. „Tabs Neo“ und „Battery Neo“ statt „Reiter Neo“ und „Akku Neo“.
- **Neu – Erklärungen antippen (Akku-Zellen):** Was bisher nur beim Überfahren mit der Maus erschien, zeigt am Handy
  ein Tippen als kleine Blase: „rein / raus“, „Wirkungsgrad“, im Modul-Fenster „SOC (BMS)“ und „SOC geschätzt“ und
  der Hinweis „Ausgleich unbekannt“. Auf Geräten ohne Maus tragen diese Stellen ein ⓘ. Gilt auch für „Akku Neo“.
- **Neu – Verlauf am Rand der Reiterleiste:** Passen nicht alle Reiter in die Leiste (Handy), blendet sie am Rand
  aus, wo noch Reiter kommen. Klassisch und Neo.
- **Neu – Daten-Import am Handy:** Am Handy und in der Home-Assistant-App sagt die Karte oben „Bitte am PC öffnen“.
  Bedienen lässt sie sich weiter.
- **Begleit-Integration 0.11.0:**
  - Tageslogs: Der Dialog sagt in der Sprache von Home Assistant, was nicht passt (Pfad ohne `/`, HVM statt HVS, zu
    viele Türme). Bisher stand dort ein deutscher Satz.
  - Hinweis „Kennzahl-Sensoren liefern nichts mehr“: je Sensor ein Link, der die Entitäten-Liste mit ihm öffnet, die
    Schritte als Liste und warum es keinen Knopf zum Löschen gibt (die Einträge gehören nicht zur Integration).
- **Doku:** Dashboard ohne Helfer und `steuerung: false`, englische Kartennamen, „Am Handy“ mit Erklärungen,
  Reiterleiste und Daten-Import; Bild 10 (Handy) zeigt die Erklärung als Blase, Bilder 37 und 39 neu.
- **Stand der Prüfung:**
  - Wegwerf-Home-Assistant **2026.12.0, 2026.11.3 und 2024.11.3** ohne Helfer, mit nachgebautem Wechselrichter
    (`dev/dashboard-ohne-helfer/`): Reiter „Steuerung“ als Admin mit „Ansehen“, als Gast ohne; `steuerung: false`;
    `akku: control:` mit eigenem Helfer; „Karte hinzufügen“ mit fünf Reitern; danach **Anlegen** im Fenster, dann
    Dashboard und feste Konfiguration ohne Fehlerkarte und ohne Ausnahme. Alle Reiter durchgeklickt.
  - Dashboard-Strategie mit Attrappen 35 von 35.
  - Testseite bei 375 px mit Touch: Blase auf, zu, Wechsel, im Modul-Fenster, „Ausgleich unbekannt“ und in „Akku Neo“;
    Reiterleiste klassisch und Neo; Daten-Import-Hinweis am Handy ja, am PC nein.
  - Kartenauswahl mit gespeicherter Sprache Deutsch und Englisch: alle Namen und Beschreibungen übersetzt, keine rohen
    Schlüssel (Englisch u. a. „Tabs Neo“, „Battery Neo“, „Data import“).
  - Begleit-Integration: Attrappen-Tests ohne Fehler (Tageslogs-Dialog, Hinweise, Kennzahlen).
## „Ruht“ ohne Leistungs-Sensoren (Akku-Steuerung 0.30.2) · Maus-Anzeige (PV-Auswertung 0.9.7) · BMS-Log: Uhrzeit und „Lesevorgang läuft“ (Akku-Zellen 0.29.2) · Doku · Paket 1.35.2
**Nach dem Update: nichts tun** (Seite neu laden). Mit der Begleit-Integration 0.10.2: **HA neu starten**.

- **Behoben – „ruht“, obwohl der Akku lädt oder entlädt:** Der Kopf der Akku-Steuerung (auch eingebettet in der
  PV-Auswertung, Reiter „Akku“, und auf der Seite „Steuerung“) nahm die Leistung nur aus `charge_entity` und
  `discharge_entity`. Die stehen in keiner Vorlage; ohne sie stand dort immer „ruht“ (seit PV-Auswertung 0.1.2).
  - Fehlen die beiden, sucht die Karte jetzt die Sensoren „Speicher Ladeleistung“ und „Speicher Entladeleistung“ von
    fronius_modbus und nimmt sie, wenn es je genau einen gibt.
  - Findet sie keine, steht im Kopf kein Lade-Text, und die Zeile darunter sagt „Der Wechselrichter regelt selbst“.
    Die PV-Auswertung zeigt dann ihre eigene Akku-Leistung („Lädt mit 2,2 kW“).
  - Mit `charge_entity` / `discharge_entity` in der Karte bleibt alles wie bisher.
- **Behoben – Maus-Anzeige beim Abspielen eines Tages:** Baut die PV-Auswertung die Grafik in „Heute“ um (beim
  Abspielen wird aus der Tageskurve die Abspiel-Grafik, im selben Element), hängen sich die Maus-Handler der alten
  Grafik jetzt ab. Vorher schrieben sie weiter Werte aus dem 24-h-Fenster in den Kopf. 0.9.6 hatte das nur für ersetzte
  Grafiken behoben.
- **Behoben – „Uhr gestellt auf …“ im BMS-Log:** Der Text nannte die rohe Uhr des Akkus (UTC), die Liste sonst Ortszeit.
  Die Karte rechnet die Zeit jetzt in die Zeitzone von Home Assistant um.
- **Neu – „Lesevorgang läuft seit …“:** Liest die Begleit-Integration gerade das BMS-Log, sagt das die Kopfzeile des
  Fensters „BMS-Log“, und „Jetzt lesen“ ist so lange gesperrt (Attribut `liest_gerade`, 12 Sprachen). Mit der
  Begleit-Integration 0.10.2 wird ein fehlgeschlagenes Lesen einmal nach 30 Minuten wiederholt.
- **Doku:**
  - Drei neue Kapitel in Anleitung und Guide: **„Nach jedem Update“** (die erste Zeile jedes Release-Textes sagt ab
    jetzt, was zu tun ist: nichts tun, Blueprints aktualisieren drücken, Helfer anlegen drücken oder HA neu starten),
    **„HA Container oder Core“** (wie Dateien nach `/config` kommen, Tageslogs, was ohne Add-ons fehlt; Blueprints nie
    nach `/config/packages/` kopieren) und **„Alles wieder entfernen“**.
  - Veraltete Stellen berichtigt: „alle sechs Karten“, `?v=1.1.0`, „Sensoren von Hand“ (die bringt seit 0.9.0 die
    Begleit-Integration), ein falscher Schritt-Verweis in Schritt 9, die alte Sensor-Datei in der Fronius-Anleitung
    und „Helfer-Datei neu kopieren“ bei fehlenden Teilen der Steuerung.
  - Schritt 9 hat jetzt Import-Links für alle 15 Blueprints der Steuerung (neu: Winter-Schonung, Wochenbericht, Knöpfe
    in Meldungen).
  - Fronius-Anleitung: `charge_entity` / `discharge_entity` und die Suche ab 0.30.2.
- **Stand der Prüfung:**
  - Testseite ohne die beiden Leistungs-Sensoren („Lädt mit 2,2 kW“, „Der Wechselrichter regelt selbst“), mit
    fronius_modbus-Sensoren („lädt 2,18 kW“) und mit eigener Einstellung (unverändert).
  - Maus-Test `dev/pv-neo-scrub.test.mjs` 9 von 9, die Gegenprobe mit 0.9.6 zeigt den Fehler.
  - BMS-Log in der Testseite: „Lesevorgang läuft seit …“ mit gesperrtem Knopf, danach wieder normal; „Uhr gestellt auf“
    in Ortszeit.
  - Begleit-Integration 0.10.2 im Wegwerf-Home-Assistant 2026.12.0 mit einem nicht erreichbaren Akku: nach dem ersten
    Fehler nächster Versuch nach 30 min, nach dem Fehler der Wiederholung wieder der normale Abstand (3 h), eine
    Warnung je Fehler im Protokoll. Dazu ein Attrappen-Test (`dev/archiv-integration/test_bms_wiederholung.py`, 16 von
    16): Erfolg ohne Wiederholung, Fehler → Wiederholung, Wiederholung klappt oder scheitert, „übersprungen“, Takt aus.
  - Alle Anker- und Import-Links der Doku geprüft.
  **Was das nicht zeigt:** Die Suche nach den fronius_modbus-Sensoren lief nur auf der Testseite, nicht an einer Anlage
  ohne die beiden Einträge. Die Kapitel „HA Container oder Core“ und „Alles wieder entfernen“ sind aus dem Aufbau des
  Pakets geschrieben, nicht an einer Container-Installation und nicht durch ein echtes Entfernen nachgegangen.

## BMS-Log: Kalibrierung ohne „Sprung“ (Akku-Zellen 0.29.1) · Symbol der Ladesperre (Akku-Steuerung 0.30.1) · Paket 1.35.1
- **Geändert – Kalibrierungen im BMS-Log:** Statt „SOC 6 → 9 %“ steht jetzt „angezeigt 6 % · Ziel 9 %“. Bei der
  Feinkalibrierung springt der Ladestand nämlich nicht: Byte 9 ist der Ladestand, den das BMS gerade anzeigt (ganze
  Zahl, abgeschnitten), Byte 10 das Ziel laut Zellspannung. Das BMS führt die Anzeige danach schrittweise nach, beim
  Entladen fällt sie dann langsamer oder schneller. An einer HVS nachgerechnet: Die Anzeige rückte nur um einen Teil des
  Abstands vor. Die Grobkalibrierung wird gleich beschriftet.
  - „SOC calibration stop“ (Code 10) bekommt „(Rest)“: Das ist, was danach noch offen war.
  - Die Sprünge an den Enden (Code 16, auf 1 % bzw. 100 %) sind echt und behalten „SOC a → b %“.
  - Die Kopfzeile („Letzte SOC-Feinkalibrierung …“), der Bericht und die Kalibrierhilfe der Akku-Steuerung („laut BMS
    zuletzt kalibriert …“) bauen den Text jetzt selbst aus den Zahlen, übersetzt in alle 12 Sprachen. Das geht auch mit
    der Begleit-Integration 0.10.x und dem Paketteil `bmslog` wie bisher; ohne die Liste `kalibrierungen` bleibt der alte
    Text.
  - Der Hinweis unten im BMS-Log erklärt „angezeigt“, „Ziel“ und „Rest“ (die Aussage „springt nicht“ nur für die
    Feinkalibrierung).
  - Skript `bmslog/byd_bmslog.py`: derselbe Wortlaut im Zusatztext (`info`) und in der Ausgabe von `byd_bmslog.py info`; schon gespeicherte
    Einträge schreibt es beim nächsten Öffnen der Datenbank einmal um. Das Attribut `letzte_kalibrierung_soc` bleibt
    „6 → 9 %“, weil es in übersetzte Sätze eingesetzt wird; die Karten nehmen dafür die Zahlen aus `kalibrierungen`.
- **Behoben – Symbol der Ladesperre:** Der Helfer „Akku Ladesperre Eingriff“ (`input_boolean.akku_ladesperre_eingriff`)
  hatte `mdi:battery-lock-outline`. Das gibt es in Home Assistant 2026.12 (Material Design Icons 7.4.47) nicht, der
  Helfer zeigte kein Symbol. Jetzt `mdi:battery-lock` (Helfer-Datei deutsch und englisch, „Helfer anlegen“).
  **Schon angelegte Helfer behalten das alte Symbol:** In der YAML-Datei die Zeile ändern bzw. die neue Datei kopieren
  und die Helfer neu laden; über die Oberfläche angelegt: Einstellungen → Geräte & Dienste → Helfer → „Akku Ladesperre
  Eingriff“ → Symbol `mdi:battery-lock`. Danke an tsjjBCNBna (Issue #2).
- **Doku:** README, Anleitung und der Kopf von `archiv/akku_archiv_paket.yaml` sagen beim Tagesarchiv, dass Nachholen nur für Tage geht, die noch in der
  HA-Datenbank stehen (`recorder: purge_keep_days`, Standard 10).
- **Stand der Prüfung:** Skript-Test `dev/bmslog/test_kalibrierung.py`: Bytes vom 07.12. (fine 6 → 9), Codes 8/9/10/16,
  über 768 000 Vergleiche mit der Fassung 1.35.0 (nur der Text bei 8/9/10 anders), Umschreiben einer bestehenden
  Datenbank (zweiter Lauf ändert nichts), an einer Kopie einer echten Datenbank 1497 Einträge umgeschrieben, Code 16
  unverändert. Karten in der Testseite deutsch, englisch und polnisch, Polnisch auch am Handy-Format; ohne die Liste
  `kalibrierungen` der alte Text. Das Symbol steht in der Symbolliste von Home Assistant 2026.12.0, das alte nicht.
  **Was das nicht zeigt:** Ob die Grobkalibrierung ebenso schrittweise nachführt, ist an keiner Anlage nachgemessen –
  sie kam in diesem BMS-Log nie vor.

## Tageslogs für 2 und 3 Türme · Maus-Anzeige der PV-Auswertung ohne Fehler (PV-Auswertung 0.9.6) · Paket 1.35.0
- **Neu – Tageslogs im Format des BYD-Loggers für HVS mit 2 und 3 Türmen** (Skript `archiv/akku_archiv.py`,
  Begleit-Integration 0.10.0): je Turm ein eigenes Paar `…_BYD_BMS<t>.log` / `…_BYD_BMS<t>_SEC.log` (dazu
  `…_BYD_BMS<t>_HA.log`), aufgebaut wie bei einem Turm, Zellen und Module je Turm ab 1; `BATT.log` nennt alle
  (`NUMBMS`, `NMODULES` = Module je Turm). Alle Dateien eines Tages haben dieselben Zeitstempel: Eine Zeile gibt es nur,
  wenn alle Türme vollständig sind. Leistung `P` von der Anlage (in allen Dateien gleich), `U`, `I`, `tmin`, `tmax` und
  `Ulink` vom Turm (`tower_<t>_battery_voltage`, `…_current`, `…_temperature_min_cell`, `…_temperature_max_cell`,
  `…_output_voltage`). Bisher lehnte der Lauf mehrere Türme ab.
- **Ein Turm unverändert:** dieselben Sensoren, dieselben Bytes (der Beispieltag 02.12.2026 bleibt byte-gleich),
  Merkliste wie bisher. Mehr als 3 Türme oder Türme mit verschieden vielen Modulen: keine Dateien, die Meldung nennt den
  Grund.
- **Behoben – PV-Auswertung 0.9.6:** Die Maus-Anzeige der Diagramme lief weiter, wenn eine Meldung („Lädt …“, „kein
  Verlauf“) das Diagramm ersetzt hatte, und schrieb dann ins Leere – in Safari bei jeder Mausbewegung ein Fehler im
  Protokoll von Home Assistant („null is not an object (evaluating 'g.innerHTML …')“). Jetzt reagiert sie nur, solange
  ihr Diagramm noch steht. An der Anzeige ändert sich nichts.
- **Stand der Prüfung:** Tageslogs: Abnahme nach der Vorlage (Testdaten aus Dateien des BYD-Loggers eines HVS mit
  2 Türmen, unkenntlich gemacht): 2 Türme 5 Dateien und 3 Türme 7 Dateien Byte für Byte gleich, Skript und Integration
  gleich, eine Abfrage mit Ausfall in einem Turm ergibt in keiner Datei eine Zeile, Startwerte aus dem Zustand in HA und
  aus der Merkliste je Turm (zwei Tage), alte Merkliste eines Turms läuft weiter; alle bisherigen Tests grün.
  PV-Auswertung: Test `dev/pv-neo-scrub.test.mjs` (die alte Fassung ruft die alten Handler weiter auf, die neue nicht),
  im Browser Akku, Statistik (Tag, Monat) und Sonnen-Vorschau mit Maus-Anzeige, ohne Fehler.
  **Was das nicht zeigt:** Die Tageslogs für mehrere Türme liefen an keiner echten Anlage; die Entitäts-IDs für Turm 2/3
  sind aus dem Namensmuster von byd_hvs erschlossen, 3 Türme aus dem Format für 2 abgeleitet, und ob der BYD-Logger
  die Dateien lädt, ist offen. Den Safari-Auslöser der Maus-Anzeige habe ich nicht nachgestellt (Zustand in der
  Testseite erzwungen).

## Tageswert in „rein / raus“ (Akku-Zellen 0.29.0) · Paket 1.34.0
- **Neu:** Die Kachel „rein / raus (kWh)“ zeigt groß, was **heute** in den Akku hinein- und herausging – wählt man in
  der Tag-Leiste einen Tag, den Wert **dieses Tages** („gestern“, „Sa 5.“). Klein darunter steht wie bisher die Summe
  („gesamt …“), aus der auch der Wirkungsgrad kommt. Der Tooltip nennt beides.
- **Woher:** aus der Statistik von Home Assistant, mit denselben Zählern wie die Summe – Akku der Energie-Einstellungen
  (oder `battery:`), ohne Akku dort die Zähler der BMU. Heute in 5-Minuten-Schritten (bis jetzt), vergangene Tage
  stündlich von Mitternacht bis Mitternacht. Heute wird alle 5 Minuten neu gelesen, ein vergangener Tag nur einmal.
- **Ohne Statistik** (Zähler ohne `state_class`, Recorder aus) bleibt die Kachel wie bisher: nur die Summe.
- Neue Texte in allen 12 Sprachen; die Neo-Ansicht der PV-Auswertung übernimmt die Kachel ohne eigene Änderung.
- **Stand der Prüfung:** In der Testseite mit simulierter Statistik (heute, gestern, ein Tag der Vorwoche, zurück auf
  live; deutsch und englisch; `totals: bmu` ohne Statistik → wie bisher) und lesend mit echten Daten eines
  Home Assistant 2026.12.0 (Tageswert von gestern gegen die Statistik nachgerechnet), am Handy-Format geprüft.
  **Was das nicht zeigt:** einen Tag mit Zeitumstellung und Zähler, die mitten am Tag auf null springen (die Karte
  zählt negative Sprünge nicht mit).

## Feineinstellungen auch auf Home Assistant vor 2025.7 (Fehler seit 1.23.0) · Paket 1.33.0
- **Behoben:** Neun Blueprints – Reserve nachführen, Wochenbericht, Entlade-Bremse, Kalibrierhilfe, Laden & Halten,
  Sanftes Netzladen, Vollladen, Winter-Schonung, Zeitplan – lasen ihre Feineinstellungen und Merker seit Paket 1.23.0
  mit `from_json({})`. Den Ersatzwert in `from_json` kennt Home Assistant erst ab 2025.7. Davor brach **jeder Lauf**
  ab, sobald in der Karte eine Feineinstellung geändert war („Error rendering variables: TypeError: from_json() takes 1
  positional argument but 2 were given“); bei Laden & Halten stellte „aus“ die Notstromreserve dann nicht zurück.
  Betroffen war nur, wer Home Assistant älter als 2025.7 hat **und** eine Feineinstellung geändert hat.
- **Jetzt:** Vor `from_json` (ohne Ersatzwert) prüft ein Muster, ob im Helfer sicher gültiges JSON steht – so, wie Karte
  und Blueprints es schreiben: Zahlen, kurze Texte wie `"00:05"`, beim Wochenbericht eine Stufe verschachtelt. Alles
  andere gilt wie bisher als leer. Das gleiche Verhalten auf jedem Home Assistant ab 2024.10; das Minimum bleibt.
- **Beim Aktualisieren:** Die neun Blueprints (deutsch und englisch) tragen den Stand 1.33.0 – die Karte bietet
  „Blueprints aktualisieren“ für sie an. Die Automationen behalten ihre Eingaben.
- **Stand der Prüfung:** Die Simulationen lesen JSON jetzt wie Home Assistant vor 2025.7 (ein Argument, Fehler bei
  ungültigem Text). Mit den alten Blueprints fielen damit fünf von ihnen durch, mit den neuen laufen alle. Neuer Test
  `dev/akku-steuerung/test_json_muster.py`: Alles, was Karte und Blueprints schreiben, geht durch; 30 kaputte oder
  fremde Texte nicht; eine Zufallsprobe mit 150 000 Texten – was das Muster durchlässt, ist immer gültiges JSON; alle
  36 Stellen mit Jinja gerendert. Am Test-Home-Assistant 2024.11.3 und 2026.12.0 mit nachgebautem Wechselrichter
  (Laden & Halten über die Entladesperre, Feineinstellung im Helfer): „aus“ löst die Sperre und stellt zurück, ein Start
  mit Feineinstellung sperrt, Unsinn im Helfer wird übergangen (Laden & Halten läuft dann wie ohne Feineinstellung
  über die Reserve); im Protokoll kein Fehler aus Automationen.
  **Was das nicht zeigt:** Die übrigen acht Blueprints liefen auf dem alten Home Assistant nur in der Simulation.

## Einrichtung: Die Karte legt die Automationen der Grundfunktionen an (Akku-Steuerung 0.30.0) · Paket 1.33.0
- **Neu – „Einrichtung“ (Akku-Steuerung 0.30.0):** Die Karte stellt nur Helfer ein; am Wechselrichter schaltet erst
  eine Automation aus dem Blueprint des Pakets. Bisher hieß das: Blueprint importieren, Automation anlegen, sieben
  Entitäten von Hand eintragen. Fehlt jetzt die Automation für **Akku-Steuerung** oder **Laden & Halten**, zeigt die
  Karte Admins die Zeile **„Einrichtung: Die Automation fehlt für …“**. **Ansehen** öffnet ein Fenster mit drei
  Schritten: (1) was es schon gibt und was fehlt, (2) die Entitäten des Wechselrichters – Speicher-Steuermodus,
  Netz-Ladeleistung, Netz-Entladeleistung, Notstromreserve, wahlweise ein Notstrom-Sensor –, vorgeschlagen aus der
  Integration fronius_modbus und zum Prüfen gedacht, (3) eine Vorschau mit Probe: Home Assistant löst den Blueprint
  mit diesen Angaben auf, bevor etwas gespeichert ist. Erst **Anlegen** ändert etwas: die Blueprint-Datei, falls sie
  fehlt (unter `blueprints/automation/jdeixi/`, wo sie auch der Import aus GitHub ablegt), und die Automation –
  deutsch oder englisch wie die Karte. Die Helfer trägt die Karte so ein, wie sie in ihrer Konfiguration stehen;
  Karte und Automation benutzen damit dieselben. In 12 Sprachen.
- **Was dabei nicht passiert:** Vorhandene Automationen, Helfer und Blueprint-Dateien fasst der Assistent nie an. Gibt
  es für eine Funktion schon eine Automation – aus welchem Ordner, deutsch oder englisch, unter anderem Dateinamen
  oder als „übernommener“ Blueprint, ein- oder ausgeschaltet, nicht verfügbar oder deaktiviert –, bietet er sie nicht
  an. Die Automation der **Akku-Steuerung entsteht ausgeschaltet**; **Einschalten …** ist ein eigener Schritt mit
  Rückfrage, die den Speicher-Steuermodus von jetzt zeigt und sagt, was die Automation dann tut. „Aus“ lässt die Karte
  sofort sichern (`homeassistant.save_persistent_states`) – sonst käme die Automation nach einem Absturz von Home
  Assistant kurz nach dem Anlegen eingeschaltet wieder. Die Automation für Laden & Halten ist danach bereit, tut aber
  nichts, solange Laden & Halten aus ist.
- **Wann die Karte nichts anlegt:** Helfer des Pakets fehlen (Knopf „Helfer anlegen …“), die Blueprint-Datei ist älter
  als das Paket (Knopf „Blueprints aktualisieren …“), am Ziel liegt eine fremde Datei gleichen Namens, der Akku-Modus
  steht nicht auf „Automatik“, Laden & Halten läuft, „Reserve vorher“ ist noch gefüllt oder ein Eingriffs-Merker ist
  an – solche Reste räumte eine neue Automation sofort auf und schriebe dabei in den Wechselrichter. Geprüft wird das
  beim Öffnen und noch einmal unmittelbar vor dem Speichern. Antwortet Home Assistant auf eine Abfrage nicht, bietet
  die Karte nichts an. Ohne einen Speicher-Steuermodus (eine Auswahl mit den Optionen `auto` und `charge_from_grid`)
  erscheint die Zeile gar nicht.
- **Wieder weg:** **Alles wieder entfernen …** löscht nur, was der Assistent angelegt hat (Kennungen
  `ha_byd_logger_steuerung`, `ha_byd_logger_laden_halten`) und noch einen Blueprint des Pakets nutzt – unter denselben
  Bedingungen wie beim Anlegen. Helfer und Blueprint-Dateien bleiben. ✕ blendet die Zeile aus, bis sich ändert, was
  fehlt; `setup: false` schaltet alles ab.
- **Was der Assistent nicht macht:** Alle anderen Automationen des Pakets (Vollladen, Bremsen, Zeitplan …) legst du
  wie bisher aus ihren Blueprints an. Die Tests an der Anlage aus der Anleitung ersetzt er nicht.
- **Neues Werkzeug:** `tools/einrichtung_tabelle.py` – welche Eingabe eines Blueprints woher kommt (Rolle am
  Wechselrichter, Konfiguration der Karte, Vorgabe), steht an einer Stelle und wird an den Blueprint-Dateien geprüft:
  Kommt in einem Blueprint eine Eingabe dazu, die eine Entität wählt, fällt das beim Bauen auf.
- **Beim Aktualisieren:** Für bestehende Anlagen ändert sich nichts – wo die Automationen schon laufen, erscheint
  keine Zeile.
- **Stand der Prüfung:** Drei Test-Home-Assistant (2026.12.0, 2026.11.3 und 2024.11.3, deutsch und englisch) mit
  nachgebautem Wechselrichter, frisch ohne Automation, je 54 Prüfungen: die Gründe, aus denen die Karte nichts anlegt;
  Anlegen (Akku-Steuerung aus und nie kurz an, kein Schreiben in den Wechselrichter; Laden & Halten an und still); eine
  belegte Kennung; Entfernen; das Erkennen vorhandener Automationen (anderer Ordner, englische Datei bei deutscher
  Karte und umgekehrt, umbenannte Datei, „übernommener“ Blueprint, ausgeschaltet, nicht verfügbar, im Register
  deaktiviert, ein Rest im Register, eine fremde Datei am Ziel); Absturz von Home Assistant gleich nach dem Anlegen
  (`docker kill`) – die Automation kommt ausgeschaltet wieder. Langlauf auf allen drei: 20 Minuten nach dem Anlegen und
  nach einem Neustart hat keine Automation ausgelöst oder in den Wechselrichter geschrieben; eingeschaltet stellt die
  Akku-Steuerung auf `auto`, Laden & Halten räumt eine gefüllte „Reserve vorher“ auf. Home Assistant ohne eingebundene
  `automations.yaml`: Die Karte meldet das und räumt auf. Echter Browser (Chrome, 2026.12.0, deutsch): alle Schritte,
  Anlegen, Einschalten mit Rückfrage, Entfernen, Handy-Breite, keine Fehler in der Konsole. Gegen die Daten eines
  echten Home Assistant nur gelesen: Dort laufen beide Automationen schon – die Karte bietet nichts an.
  **Was das nicht zeigt:** An einer echten Anlage hat der Assistent noch nichts angelegt. Die Rollen am Wechselrichter
  erkennt der Prüfstand am Namen; die Erkennung über die Integration fronius_modbus ist nur an echten Daten gelesen.
  Benutzer ohne Admin-Recht und die Kurzfassung der Karte nur in der Simulation; der echte Browser nur deutsch auf
  2026.12.0; die zehn weiteren Sprachen nur auf Platzhalter geprüft und an zwei Bildern angesehen.

## Laden & Halten: wahlweise über die Entladesperre (Akku-Steuerung 0.29.0) · Paket 1.33.0
- **Neu – „Halten über Entladesperre“ (Laden & Halten, Vorgabe aus):** Laden & Halten hält den Ladestand bisher über
  die Notstromreserve. Wahlweise stellt es jetzt stattdessen den Speicher-Steuermodus über Modbus auf „Entladen
  sperren“ (`block_discharging` von fronius_modbus: Entladen 0 %, Laden frei). Das geht auch über 95 %, schreibt nichts
  über den Web-Zugang und hält den Ladestand, der gerade da ist – ein Ziel als Untergrenze gibt es dabei nicht, Sonne
  und Netzladen dürfen weiter laden. Eingeschaltet wird es in den Feineinstellungen von Laden & Halten in der Karte
  (oder als Eingabe der Automation); es gilt ab dem nächsten Start, ein laufendes Halten bleibt bei seiner Methode.
  Wer nichts einstellt, merkt nichts: Der Weg über die Notstromreserve ist unverändert.
- **So läuft es ab:** Erst laden wie bisher, dann warten, bis die Akku-Steuerung den Wechselrichter zurückgestellt
  hat, dann die Sperre setzen – bis zu 5 Versuche mit Kontrolle. Alle 5 Minuten prüft die Automation, ob die Sperre
  noch steht, und setzt sie sonst neu (Logbuch jedes Mal, Meldung höchstens alle 30 Minuten; nicht in den ersten
  2 Minuten nach einem Wechsel des Akku-Modus oder einem Start von Home Assistant). Entlädt der Akku trotz
  Sperre 5 Minuten lang (> 150 W), schreibt sie die Sperre neu und warnt. Am Ende – Uhrzeit, Schalter aus,
  Stromausfall, „Entladen“ gewählt – stellt sie zurück auf `auto`, mit Kontrolle; klappt das nicht, kommt eine
  Fehlermeldung und alle 5 Minuten ein neuer Versuch. Steht der Steuermodus am Ende schon auf `auto` (der
  Wechselrichter ist selbst zurückgefallen), schreibt sie einmal `auto` nach, damit keine Entlade-Rate von 0 % stehen
  bleibt. Die Notstromreserve wird in so einem Lauf nie geschrieben.
- **ACHTUNG, Stromausfall:** Wie sich die Sperre im Notstrombetrieb verhält, steht nicht in der Fronius-Anleitung
  und ist **nicht getestet** – schlimmstenfalls ist der Akku voll und das Haus dunkel. Sind bei Laden & Halten
  Sensoren für den Stromausfall eingetragen, löst die Automation die Sperre sofort (ohne die 30 Sekunden Wartezeit
  des bisherigen Auslösers); ohne Sensoren warnen Karte und Meldungen deutlich. Läuft Home Assistant beim
  Stromausfall selbst nicht mehr, bleibt die Sperre stehen. **Für angekündigte Abschaltungen deshalb weiter die
  Notstromreserve nehmen**, bis der Notstrom-Test gemacht ist.
- **Zusammenspiel:** Die **Lade-Bremse** hat Vorrang – solange sie eingreift, wartet Laden & Halten und sperrt danach
  wieder. Die **Ladesperre** („Modul nachrüsten“) weicht, solange über die Entladesperre gehalten wird; ist ihr
  Schalter schon beim Start an, hält Laden & Halten von selbst über die Notstromreserve (Laden und Entladen zugleich
  sperren kann der Speicher-Steuermodus nicht). Zeitplan und Winter-Schonung starten Laden & Halten wie bisher und
  bekommen damit die eingestellte Methode.
- **In der Karte (Akku-Steuerung 0.29.0):** neue Feineinstellung „Halten über Entladesperre (Modbus)“ bei
  Laden & Halten, mit Warnhinweis – und einem Satz mehr, wenn in der Automation kein Sensor für den Stromausfall
  eingetragen ist. Die Rückfrage vor dem Start sagt, wie gehalten wird. Status „hält bei … % bis … · Entladen
  gesperrt, Laden bleibt frei“, „wartet auf die Lade-Bremse“, „an, aber das Entladen ist gerade nicht gesperrt“ und
  nach dem Ende „die Entladesperre ist noch nicht gelöst“. Die Sperre gilt nicht als „von außen gesteuert“, die Kachel
  „Steuermodus“ nennt Laden & Halten, die Hinweise zur Obergrenze 95 % entfallen bei dieser Methode. In 12 Sprachen.
  Der Fahrplan rechnet noch wie mit der Notstromreserve (Untergrenze); tatsächlich bleibt der Akku auf dem höchsten
  erreichten Stand.
- **Neuer Helfer:** `input_boolean.akku_halten_sperre_eingriff` (Merker „hält über Entladesperre“) – in
  `fronius-gen24/akku_steuerung_helfer.yaml` und in „Helfer anlegen“ der Karte. Ohne ihn startet die neue Methode
  nicht und sagt das in der Meldung.
- **Beim Aktualisieren:** Die Blueprints „Laden & Halten“ und „Ladesperre“ haben neue Eingaben, alle mit Vorgabe –
  bestehende Automationen laufen nach dem Aktualisieren weiter wie bisher. Die Karte meldet einen fehlenden Helfer
  („Helfer des Pakets fehlen: 1.“); er wird nur für die neue Methode gebraucht.
- **Stand der Prüfung:** Simulation (`dev/akku-steuerung/test_laden_halten.py`, 72 Abläufe, davon 44 neue; deutsch und
  englisch). Dazu zwei Test-Home-Assistant (2026.12.0 und 2024.11.3) mit nachgebautem Wechselrichter, vom Stand 1.31.1
  aus aktualisiert: Die alten Automationen laufen weiter, der Weg über die Notstromreserve bleibt, wie er war; ohne den
  neuen Helfer startet die neue Methode nicht und meldet das. Mit ihm: sperren (Notstromreserve unberührt), nach
  einem Rückfall auf `auto` mit der nächsten Prüfung neu sperren, Stromausfall, „Jetzt beenden“ aus der Meldung, ein
  Steuermodus, der nichts annimmt (Warnung, später neu gesperrt), erst aus dem Netz laden und dann sperren, Ende nach
  Uhrzeit, Ladesperre an → Notstromreserve.
  **Was das nicht zeigt:** Der nachgebaute Wechselrichter folgt jeder Auswahl sofort und kennt keine eigenen Raten –
  der Fall „der Wechselrichter fällt selbst zurück und lässt die Entlade-Rate auf 0 % stehen“ samt dem Nachschreiben
  von `auto` lief nur in der Simulation. Auf 2024.11.3 lief die Methode zuerst über die Eingabe der Automation – die
  Feineinstellungen der Karte brachen dort ab (Fehler seit 1.23.0, behoben in diesem Paket, siehe oben); seitdem auch
  über die Feineinstellung, auf 2024.11.3 und 2026.12.0. In der echten Karte mit echten Automationen (Test-Home-Assistant
  2026.12.0): „Laden & Halten“ mit Entladesperre steht nach 3 s auf `block_discharging`, die Notstromreserve bleibt
  unberührt, das Ende stellt nach 6 s auf `auto` zurück.
  **An einer echten Anlage ist die Entladesperre noch nicht gelaufen,** auch nicht bei Stromausfall. Die Zahl
  „Notstromreserve“ bleibt Pflicht-Eingabe der Automation, auch wenn nur über die Sperre gehalten wird.

## Helfer anlegen in der Karte (Akku-Steuerung 0.28.0) · Akku-Zellen 0.28.0 · Paket 1.33.0
- **Neu – „Helfer anlegen“ (Akku-Steuerung 0.28.0):** Die Helfer der Akku-Steuerung kamen bisher nur aus der Datei
  `fronius-gen24/akku_steuerung_helfer.yaml` – kopieren, prüfen, neu starten, und bei jeder Version mit neuen Helfern
  wieder. Jetzt kann die Karte sie anlegen: Fehlt ein Helfer des Pakets, zeigt sie Admins die Zeile **„Helfer des
  Pakets fehlen: 55.“** (auf der Seite „Steuerung“ ganz oben, sonst über den Modus-Knöpfen). **Ansehen** listet die
  fehlenden mit Name und Entitäts-ID, **Anlegen** legt die gewählten an – dieselben 55 Helfer mit denselben
  Entitäts-IDs, Grenzen und Vorgaben wie in der Datei, so, als hätte man sie in Home Assistant selbst angelegt. Ohne
  Datei, ohne Neustart; die Karte zeigt die neuen Funktionen, sobald das Fenster zu ist. Jeder neue Helfer beginnt mit
  der Vorgabe des Pakets (Stufen „Aus“, Modus „Automatik“, Schalter aus) – eingeschaltet wird dadurch nichts.
  Angeboten wird alles, was fehlt, außer Helfern, deren Aufgabe in der Karte ein eigener Helfer übernimmt. Die Karte
  legt nur Helfer an (keine Sensoren, keine Automationen) und ändert oder löscht keinen bestehenden. ✕ blendet die
  Zeile aus, bis ein weiterer Helfer fehlt; `helpers: false` schaltet alles ab. In 12 Sprachen. Beschrieben in der
  [Anleitung](docs/anleitung.md#helfer-anlegen-in-der-karte).
- **Was das Fenster dazu sagt:** Gibt es die Automation der Akku-Steuerung schon, stellt sie den Wechselrichter einmal
  auf „Automatik“, wenn der Modus-Helfer neu entsteht. Steht der Akku nicht auf „Automatik“ oder greift gerade etwas
  ein, fragt die Karte erst nach. Wer von der YAML-Datei umsteigt (Datei entfernt, neu gestartet, dann in der Karte
  angelegt): Zahlen, Texte und Zeiten bekommen ihren letzten Wert zurück, Stufen, Modus und Schalter beginnen bei
  „Aus“ bzw. „Automatik“ – und danach braucht es **einen Neustart**, sonst lösen Automationen nicht zu einer Uhrzeit
  aus einem dieser Helfer aus (Ende des Netzladens, „Halten bis“). Wer die Helfer aus der YAML-Datei hat, bleibt am
  besten bei der Datei; auch darauf weist das Fenster hin. Ein deaktivierter Helfer wird nicht angelegt.
- **Karte hinzufügen:** Gibt es noch gar keine Helfer, trägt „Karte hinzufügen“ jetzt auch die Lade-Bremse ein
  (`brake: true`) – nach dem Anlegen der Helfer ist dann alles da.
- **Behoben:** Die Zeile „Blueprints älter als das Paket“ erschien in einem ruhigen Home Assistant manchmal erst mit
  der nächsten Zustandsänderung statt gleich beim Öffnen der Seite.
- **Doku – Tageslogs mit Home Assistant Container (Docker):** README und Anleitung nannten für „Tageslogs – Ordner“
  nur den Weg von Home Assistant OS (Netzwerkspeicher → `/share/<Name>`). Neu steht dabei: mit Home Assistant
  Container die Freigabe am Rechner einhängen, den Ordner dem Container als Volume geben und einen Unterordner aus
  Sicht des Containers eintragen. Dass es die Tageslogs bisher nur für HVS mit einem Turm gibt, steht jetzt vorne.
  Dieselben Texte hat die Begleit-Integration ab 0.9.1 im Dialog.
- **Akku-Zellen 0.28.0 – „gesamt“ an der Kachel „rein / raus (kWh)“:** Ohne Akku in den Energie-Einstellungen (oder
  mit `totals: bmu`) zeigt die Kachel die Zähler der BMU – die Summe über die ganze Laufzeit des Akkus. Dort stand
  nur die Zahl, und „12.345 / 11.012“ ließ sich als Tageswert mit Komma lesen. Jetzt steht „gesamt“ dahinter (so wie
  „seit …“ bei den Akku-Zählern), und der Tooltip von „rein / raus“ und „Wirkungsgrad“ sagt: Zähler der BMU über
  die ganze Laufzeit, kein Tageswert. In 12 Sprachen. Mit Akku in den Energie-Einstellungen ändert sich nichts.
  Die Karte „Akku“ der PV-Auswertung Neo zeigt dasselbe.
- **Doku – Weg zu den Energie-Einstellungen:** Die Anleitung nannte bei „Kein Akku in den Energie-Einstellungen“
  den Knopf „Akku hinzufügen“. Er heißt **Batteriesystem hinzufügen** (Abschnitt „Heimspeicher“, früher
  „Batteriespeicher zuhause“). In neueren Home-Assistant-Versionen öffnet Einstellungen → Dashboards → Energie
  zuerst das Energie-Dashboard; die Einstellungen liegen dort hinter dem Stift oben rechts. Nachgesehen in Home
  Assistant 2026.12.0 und 2024.11.3.
- **Beim Aktualisieren:** Karten aktualisieren und den Browser neu laden – mehr nicht. Blueprints und Helfer-Datei
  ändern sich in dieser Version nicht. Wer alle Helfer des Pakets hat, sieht nichts Neues – außer dem Wort „gesamt“
  an der Kachel „rein / raus“, wenn kein Akku in den Energie-Einstellungen steht. Wem Helfer fehlen (zum
  Beispiel die einer Funktion, die er nicht nutzt), sieht als Admin einmal die neue Zeile: anlegen, mit ✕ ausblenden
  oder `helpers: false`. Wer die Helfer aus der YAML-Datei hat: lieber die Datei neu kopieren (steht im Fenster).
- **Geprüft:** In Test-Home-Assistant 2026.12.0 und 2024.11.3, je mit 34 Blueprints und 20 Automationen des Pakets.
  **Frische Installation** (kein Helfer): 55 Helfer angelegt in 0,2 s; danach und nach einem Neustart sind alle da,
  Entitäts-ID und Register wie mit der Datei, Namen deutsch bzw. englisch, Grenzen, Schritt, Einheit, Optionen und
  Symbol wie in der Datei, die ersten Zustände wie beschrieben, alle bearbeitbar, keine Automation „nicht verfügbar“,
  nach dem Neustart kein Fehler im Protokoll. Die Automationen bemerkten das Anlegen (38 Auslösungen). Auf 2026.12.0
  war der einzige Dienst-Aufruf dabei „Speicher-Steuermodus → auto“ der Akku-Steuerung, und die Zeit-Auslöser (Ende
  des Netzladens, „Halten bis“) lösten ohne Neustart aus. Auf 2024.11.3 kennt der Prüfstand die Auswahl des
  Wechselrichters nicht: Derselbe Aufruf scheiterte dort (8 Fehlerzeilen im Protokoll bis zum Neustart) – was er dort
  an einem Wechselrichter schaltet, ist nicht gesehen. **Umstieg von der YAML-Datei** (Werte gesetzt, Datei entfernt,
  Neustart, angelegt): Ziel-Ladestand, Zeitplan-Zeiten und „zuletzt voll“ kamen zurück, Modus, Stufen und Schalter
  begannen bei „Automatik“/„Aus“; die Zeit-Auslöser blieben ohne Neustart stumm, auch nach „Automationen neu laden“,
  und lösten nach dem Neustart wieder aus – ebenso nach Aus- und Einschalten der Automation (2026.12.0).
  **Deaktivierter Helfer** (Kennung schon vergeben): Das Fenster nennt ihn „gibt es schon, ist aber deaktiviert“ und
  sperrt ihn, die Zeile zählt ihn nicht mit, die Karte legt nichts an, es bleibt kein „…_2“ zurück. **Datei und Karte
  gemischt:** Die Datei gewinnt, die Werte bleiben, je doppeltem Helfer eine Fehlerzeile pro Start. **In der Karte im
  Browser** (2026.12.0): Zeile und Fenster für Admins in der Karte, kompakt, auf der Seite „Steuerung“ (dort alle 55
  über das Fenster angelegt) und englisch; nicht mit `helpers: false`, in `layout: now` und für Benutzer ohne
  Admin-Recht (deren Anlegen lehnt auch Home Assistant selbst ab). Auf 2024.11.3 alle 55 über das Fenster angelegt,
  mit der Lade-Datei des Pakets. Ein abgelehntes Anlegen mitten in der Liste: Die übrigen laufen weiter, das Fenster
  nennt den Fehler; ein Helfer, der sich nicht fertig einrichten ließ, wurde wieder entfernt. Zwei Karten auf einer
  Seite legen nichts doppelt an. Nach „Schließen“, ✕ oder Klick daneben zeigt die Karte gleich den neuen Stand – auch
  in einem verdeckten Browserfenster, in dem der Browser das Schließen erst später meldet. ✕ an der Zeile blendet
  sie aus, sie kommt wieder, sobald ein weiterer Helfer fehlt. Gegen die Daten eines echten Home Assistant 2026.12.0
  gerechnet (54 der 55 Helfer vorhanden, der 55. durch einen eigenen ersetzt): Die Karte bietet dort nichts an.
  **Nicht geprüft:** das Anlegen in einem echten Home Assistant an einer echten Anlage (dort fehlt kein Helfer – was die
  Automationen einer echten Anlage beim Anlegen schalten, ist darum nur am Prüfstand mit Test-Entitäten gesehen); der
  Weg über den Marketplace-Download; Safari und die Home-Assistant-App; Home Assistant älter als 2024.11.

## Blueprints aktualisieren in der Karte (Akku-Steuerung 0.27.0) · Paket 1.33.0
- **Neu – „Blueprints aktualisieren“ (Akku-Steuerung 0.27.0):** Der Marketplace bringt nur die Karten; Blueprints
  blieben bisher auf dem alten Stand, bis man sie selbst neu importierte oder kopierte. Jetzt sieht die Karte nach:
  Ist ein Blueprint des Pakets in Home Assistant älter als im installierten Paket, zeigt sie Admins die Zeile
  **„Blueprints älter als das Paket: 3.“** (auf der Seite „Steuerung“ ganz oben, sonst über den Modus-Knöpfen).
  **Ansehen** listet jeden Blueprint mit Datei, „Stand alt → neu“ und der Automation, die ihn nutzt;
  **Aktualisieren** überschreibt die gewählten Dateien mit der Fassung aus dem Paket – gleich, ob importiert oder von
  Hand kopiert, in der Sprache, die dort liegt. Die Eingaben der Automationen bleiben. Was das Fenster dazu sagt:
  Die Dateien werden überschrieben (eigene Änderungen und Kommentare gehen verloren, ein Zurück gibt es nicht);
  Home Assistant startet sofort die Automationen neu, für die sich etwas ändert – läuft dort ein Ablauf, bricht er
  ab. Steht der Akku nicht auf „Automatik“ oder greift gerade etwas ein (Laden & Halten, Vollladen, eine Bremse …),
  fragt die Karte erst nach. Nach dem Aktualisieren meldet sie, falls eine Automation nicht mehr verfügbar ist.
  ✕ blendet die Zeile aus, bis ein Paket wieder neuere Blueprints bringt; `blueprints: false` schaltet alles ab.
  In 12 Sprachen. Beschrieben in der
  [Anleitung](docs/anleitung.md#blueprints-aktualisieren-in-der-karte).
- **Neu – jeder Blueprint trägt seinen Stand:** im Kopf der Datei steht `author: ha-byd-hvs-hvm-logger 1.30.0` – die
  Paket-Version, in der sich der Blueprint zuletzt geändert hat (bisher stand dort `akku-zellen-card`). Daran erkennt
  die Karte, was älter ist. Die deutsche und die englische Datei eines Blueprints tragen denselben Stand. Sonst ist an
  den 34 Blueprints in dieser Version nichts anders.
- **Neu – `dist/ha-byd-hvs-hvm-logger-blueprints.js`:** alle Blueprints des Pakets als eine Datei neben den Karten.
  Die Karte lädt sie erst, wenn ein Admin „Aktualisieren“ drückt – aus dem eigenen Home Assistant, nichts kommt aus
  dem Internet. Die Karte fasst nur Blueprints dieses Pakets an (Dateiname und `author`-Zeile müssen passen) und legt
  keine neuen an.
- **Beim Aktualisieren:** Karten aktualisieren und den Browser neu laden. Danach zeigt die Akku-Steuerung Admins
  **einmal alle Blueprints des Pakets als „Stand unbekannt“** – Dateien aus einem Paket vor 1.33.0 tragen noch keinen
  Stand, auch wenn ihr Inhalt schon aktuell ist. Einmal „Aktualisieren“, dann stimmt die Anzeige; Automationen, für die
  sich dabei nichts ändert, laufen ungestört weiter. Wer das nicht will: ✕ oder `blueprints: false`. Wer die Karten von
  Hand kopiert, kopiert `ha-byd-hvs-hvm-logger-blueprints.js` mit. Helfer ändern sich in dieser Version nicht.
- **Geprüft:** In drei Test-Home-Assistant – 2026.12.0 und 2026.11.3 mit der Karte unter `/local/akku-steuerung/`,
  2024.11.3 mit der Lade-Datei des Pakets wie über den Marketplace – mit je 34 von Hand kopierten Blueprints aus
  Paket 1.26.0 und 20 Automationen daraus: Die Zeile erscheint in der Karte, in der kompakten Karte und auf der Seite
  „Steuerung“; nicht mit `blueprints: false`, in `layout: now` und für Benutzer ohne Admin-Recht. Alle 34 zu
  aktualisieren dauerte 8,1 s (2026.11.3: 5,5 s, 2024.11.3: 6,7 s). Danach tragen alle den Stand des Pakets, alle 20
  Automationen blieben „an“, im Protokoll steht kein Fehler, eine fremde Datei mit gleichem Namen in einem anderen
  Ordner blieb unberührt. **Der Fall nach dem Update auf 1.33.0** (Inhalt schon aktuell, nur der Stand fehlt; in
  2026.12.0): 34 Blueprints aktualisiert, keine der 20 Automationen wurde neu angelegt; Gegenprobe mit geändertem
  Inhalt eines Blueprints: genau seine Automation wurde neu angelegt. Die von Home Assistant
  geschriebenen Dateien sind in den Daten gleich mit denen des Pakets (anders ist nur seine Schreibweise der
  Auswahlfelder; alle 1074 `!input`-Stellen sind erhalten, die Kommentare weg). Ein über Home Assistant von GitHub
  importierter Blueprint (unter `jdeixi/`) wird genauso erkannt und behält seine Quelladresse; von Hand kopierte
  bekommen keine. Außerdem: Teilauswahl (2 von 34), die Fehlerwege (Blueprint-Datei fehlt, passt nicht zur Karte,
  Automation danach „nicht verfügbar“) und das Fenster im Handy-Format. Die Nachfrage: im Test-Home-Assistant mit dem
  Modus „Laden aus Netz“, in der Simulation mit laufendem Laden & Halten (Knopf gesperrt, bis der Haken sitzt); dass
  die Karte auch Vollladen, Lade-Bremse, Kalibrierhilfe, Entlade-Bremse, Lastspitzen und Einspeisen als „läuft
  gerade“ erkennt, mit gestellten Zuständen. Probe mit einer Automation, die gerade in einer Wartezeit steckt: Ändert
  sich nur der Kopf des Blueprints, läuft sie weiter; ändert sich der Inhalt, bricht der Ablauf ab. Die übrige Karte:
  sieben vorhandene Bilder der Anleitung neu aufgenommen – gleiche Größe, anders nur Uhrzeiten und der Wochentag.
  Die Simulationen aller Blueprints (deutsch und englisch) laufen mit den geänderten Dateien durch wie vorher.
- **An einer echten Anlage:** Mit Akku-Steuerung 0.28.0 in einem echten Home Assistant (2026.12.0) einmal
  „Aktualisieren“ gedrückt: Danach tragen alle 15 Blueprints dort ihren Stand, die Automationen laufen weiter, im
  Protokoll steht kein Fehler dazu.
- **Nicht geprüft:** das Herunterladen der Blueprint-Datei über den Marketplace (nur im Quelltext nachgelesen: er lädt alle Dateien aus
  `dist/`); die Dauer bei sehr vielen Automationen (Home Assistant lädt nach jeder Datei alle Automationen neu);
  Safari und die Home-Assistant-App am Handy.

## Dashboard „BYD Akku“: eigene Einstellungen für die Akku-Karte (`akku:`, 0.2.0) · Paket 1.31.1
- **Neu – `akku:` im Dashboard „BYD Akku“ (0.2.0):** Das Dashboard nahm für die Akku-Karte bisher nur, was es selbst
  fand – die Helfer mit den Namen aus dem Helfer-Paket und den Ladestand ohne Kommastelle. Wer einen Helfer der
  Akku-Steuerung anders benannt hat, sah darum im Reiter „Steuerung“ den Hinweis „Helfer fehlen“, obwohl nichts fehlte;
  und `soc_decimals` ließ sich nur setzen, indem man unter `card:` alle Reiter selbst festlegte – dann richtet sich das
  Dashboard nicht mehr selbst ein. Jetzt: ✏ → unter `type: custom:byd-akku` ein Block **`akku:`** mit allem, was
  `akku-neo-card` versteht. Er kommt zu dem Gefundenen dazu; `control:` wird Schlüssel für Schlüssel ergänzt, es genügt,
  was abweicht:

  ```yaml
  type: custom:byd-akku
  akku:
    soc_decimals: 1
    control:
      power_entity: input_number.meine_ladeleistung
  ```

  Findet das Dashboard keine Helfer und bringt erst `akku.control` die Steuerung mit, kommt der Reiter „Steuerung“
  dazu. Wer die Reiter unter `card.tabs` selbst festlegt, bestimmt sie weiter allein. **Ohne `akku:` ändert sich
  nichts.**
- **Beim Aktualisieren:** Karten aktualisieren und den Browser neu laden – mehr nicht. Blueprints, Helfer und Skripte
  ändern sich in dieser Version nicht.
- **Geprüft:** 20 Fälle ohne Browser (`generate()` mit Attrappen) und 11 Fälle mit den echten Karten des Pakets am
  Prüfstand (Home Assistant ohne Helfer, nur mit Kennzahl-Sensor, mit den Helfern des Pakets): gleiche Reiter wie ohne
  `akku:`, die Werte kommen an der Akku-Karte und im Reiter „Steuerung“ an. In einem echten Home Assistant 2026.12.0
  (HVS, 5 Module; ein Helfer der Steuerung heißt dort anders, der Ladestand kommt vom Wechselrichter): Ladestand mit
  einer Kommastelle, der Hinweis „Helfer fehlen“ ist weg, die Steuerung ist dieselbe wie in der dort selbst gebauten
  Ansicht. **Nicht geprüft:** die Eingabe über ✏ im echten Home Assistant (dort haben wir die Konfiguration direkt
  gesetzt); `akku:` in einem älteren Home Assistant (2024.11); am Handy.

## Dashboard „BYD Akku“ zum Auswählen · BMS-Log: „Events additional info“ · Kennzahl-Sensoren aus der Begleit-Integration · Akku-Zellen 0.27.0 · Paket 1.31.0
- **Neu – Dashboard „BYD Akku“ zum Auswählen (0.1.0):** Einstellungen → Dashboards → Dashboard hinzufügen → unter
  „Community-Dashboards“ steht **BYD Akku**. Es zeigt die neue Ansicht (Statistik, Heatmap, Sonnen-Vorschau, Akku, mit
  der Akku-Steuerung auch „Steuerung“) und öffnet auf „Akku“ – ohne eine Zeile YAML. Es **richtet sich bei jedem Öffnen
  selbst ein**: Trend, sobald es den Kennzahl-Sensor gibt; Steuerung, sobald es ihre Helfer gibt. Es schreibt nichts
  und ändert kein bestehendes Dashboard. Anpassen über ✏ (`card:` mit den Einstellungen von `reiter-neo-card`) oder
  „Kontrolle übernehmen“. Wo es den Bereich „Community-Dashboards“ noch nicht gibt (z. B. Home Assistant 2024.11):
  leeres Dashboard → Raw-Konfigurationseditor → `strategy: { type: custom:byd-akku }`. Sind die Karten des Pakets nicht
  geladen, steht ein Hinweis da statt eines Fehlers. In 12 Sprachen. Kommt mit der Lade-Datei des Pakets von selbst.
- **Neu – BMS-Log: „Events additional info“ entschlüsselt (Code 21; BMS-Log-Skript, Akku-Zellen 0.27.0):** Zu jedem
  „Events record“ schreibt das BMS in derselben Sekunde einen Zusatzeintrag. Er nennt SOC, SoH, Akku- und
  Ausgangsspannung, die **Nummer der höchsten und der tiefsten Zelle**, den wärmsten und kältesten Fühler und die
  anstehenden Warnungen. Die Karte zeigt das übersetzt und nennt das Modul dazu, z. B. „Warnung 1: Cells UnderVoltage ·
  SOC 10 % · 507,1 V · höchste Zelle Nr. 55 (Modul 2) · tiefste Nr. 15 (Modul 1)“. Schon gespeicherte Einträge werden
  beim nächsten Start nachträglich entschlüsselt. Mit der Begleit-Integration ab 0.9.0 genauso.
- **Doku – Kennzahl-Sensoren kommen mit der Begleit-Integration ab 0.9.0 von selbst:** Schritt 5 der Anleitung entfällt
  dann (keine Datei, kein Neustart). `helfer/byd_akku_zellen.yaml` und `helfer/UI-Helfer.md` bleiben als Weg ohne die
  Integration. Wer die Sensoren schon hat, behält sie – die Integration legt nichts doppelt an.
- **Doku – Adresse des Akkus:** Die Begleit-Integration hat sie ab 0.9.0 in ihren eigenen Einstellungen (byd_hvs
  liefert nur noch den Vorschlag).
- **Beim Aktualisieren:** Karten aktualisieren und den Browser neu laden – mehr nicht. Wer das BMS-Log-Skript nutzt,
  kopiert `byd_bmslog.py` neu. Blueprints und Helfer ändern sich in dieser Version nicht.
- **Geprüft:** Dashboard in einem Test-Home-Assistant 2026.11.3 (Auswahl, Anlegen, Trend und Steuerung, `card:`,
  auch mit nur der Lade-Datei des Pakets) und 2024.11.3 (dort mit `strategy:` in der Dashboard-Konfiguration; die
  Ansicht lädt ohne Fehler). Seit 07.12.2026 läuft es in einem echten Home Assistant 2026.12.0 mit einem HVS
  (5 Module), in dem die Karten einzeln als Ressourcen eingetragen sind: „BYD Akku“ steht in der Auswahl, das
  Dashboard öffnet auf „Akku“, zeigt alle fünf Reiter und findet Trend und Steuerung von selbst (dort mit
  `strategy:` angelegt, nicht über den Klickweg). Code 21 gegen Be Connect an 633 Einträgen zweier HVM-Türme (jedes
  Feld gleich) und an einem eigenen HVS-Log mit 12.931 Einträgen; die genannte tiefste Zelle lag im Tagesarchiv in 52
  von 52 Fällen höchstens 3 mV über dem Tiefstwert. Im echten Home Assistant (Begleit-Integration 0.9.0) waren nach
  dem Update 494 von 497 Einträgen der letzten 90 Tage entschlüsselt, die Karte zeigt sie übersetzt.
  **Nicht geprüft:** das Dashboard am Handy; der Klickweg „Dashboard hinzufügen“ im echten Home Assistant und der über
  den Raw-Konfigurationseditor in einem älteren (dort haben wir die Konfiguration direkt gesetzt); „Kontrolle
  übernehmen“; Code 21 bei mehreren Türmen; die Warnungen außer Battery/Cells Over- und UnderVoltage (sie stehen mit
  „?“) und das Fault-Wort gegen Be Connect; die Nummern der Temperaturfühler.
- **Nachtrag zu 1.30.1 (Tageslogs):** Das Neu-Schreiben lief am 07.12.2026 in einem echten Home Assistant
  (Begleit-Integration 0.9.0): neun Tage, in den `…_SEC.log` ist jedes Ausgleichs-Wort das alte mit umgedrehten
  16 Bit, sonst ist dort nichts anders; ein Tag ist Byte für Byte gleich mit der am Prüfstand erzeugten Vorlage.

## Ausgleichs-Marken an der richtigen Zelle · Akku-Zellen 0.26.1 · Archiv-Skript 1.6.1 · Paket 1.30.1
- **Behoben – Ausgleich (Balancing) je Zelle war gespiegelt (Akku-Zellen 0.26.1):** Die Karte las die Bitmaske von
  byd_hvs von links („erstes Bit = Zelle 1“). byd_hvs liefert aber die Register des Akkus, wie sie sind: 16-Bit-Worte,
  in denen das niedrigste Bit die erste Zelle ist. Die Marke „wird ausgeglichen“ stand deshalb innerhalb jeder Gruppe
  von 16 Zellen an der gespiegelten Stelle (Zelle 1 ↔ 16, 2 ↔ 15 …; bei HVS-Modulen mit 32 Zellen in beiden Hälften) –
  in der Übersicht, im Modul-Fenster und beim Abspielen eines Tages, seit es die Anzeige gibt. **Nicht** betroffen: wie
  viele Zellen ausgeglichen werden, „Ausgleich je Modul“ in „Verlauf & Bericht“ und alle Spannungen und Temperaturen.
- **Importierte Tage bleiben richtig:** Tage aus Dateien des BYD-Loggers (Daten-Import) waren schon bisher richtig; die
  Karte erkennt sie im Tagesarchiv und zeigt sie wie vorher. Ausnahme: ein Tag, der halb aus dem Logger und halb aus
  Home Assistant stammt (der Tag des Umstiegs) und schon im Archiv liegt – dort bleibt der Logger-Teil gespiegelt. Neue
  solche Tage rechnet das Archiv beim Zusammenführen um (Archiv-Skript 1.6.1, Begleit-Integration 0.8.1).
- **Behoben – Tageslogs: Ausgleichs-Worte (Archiv-Skript 1.6.1, Begleit-Integration 0.8.1):** In
  `…_BYD_BMS1_SEC.log` standen die Bits jedes Ausgleichs-Worts aus demselben Grund gespiegelt. Jetzt stehen dort die
  Register, wie der BYD-Logger sie schreibt. Schon geschriebene Tage schreibt der nächste Nachtlauf einmal neu, soweit
  Home Assistant ihren Verlauf noch ganz hat (meist 10 Tage); ältere Dateien bleiben, wie sie sind.
- **Beim Aktualisieren:** Karten aktualisieren und den Browser neu laden. Wer das Archiv-Skript nutzt, kopiert
  `akku_archiv.py` neu; wer die Begleit-Integration nutzt, aktualisiert sie auf 0.8.1 und startet Home Assistant neu.
- **Geprüft:** An echten Werten eines HVS mit 5 Modulen: Schaltet das BMS den Ausgleich einer Zelle ein, sinkt ihre
  gemessene Spannung um rund 0,4 mV und steigt beim Ausschalten wieder – mit der neuen Zuordnung sichtbar, mit der alten
  nicht (0,0 mV); im Verlauf von Home Assistant, im Tagesarchiv und in einem Tageslog. Die zwei tiefsten Zellen des
  Akkus, die nach der alten Anzeige ausgeglichen wurden, wurden es in der geprüften Nacht nicht. Seit 07.12.2026 läuft die Karte in einem echten
  Home Assistant 2026.12.0; die Marken stimmen dort mit dem Rohwert des Akkus überein. **Nicht geprüft:** HVM (16 Zellen
  je Modul) und mehrere Türme an einer echten Anlage – die Regel ist dieselbe, gesehen haben wir es dort nicht. Die neu
  geschriebenen Tageslogs und das Zusammenführen liefen nur am Prüfstand (mit den echten Werten eines Tages), noch in
  keinem echten Home Assistant.

## Karten sagen, was fehlt · Ein-Klick-Links · Schnellstart in drei Stufen · Laden & Halten: höchstens 95 % Notstromreserve · Akku-Zellen 0.26.0 · Akku-Steuerung 0.26.0 · PV-Auswertung 0.9.5 · Paket 1.30.0
- **Neu – „Keine Zelldaten“ sagt, was fehlt (Akku-Zellen 0.26.0):** Statt der einen Frage steht jetzt da, woran es
  liegt: byd_hvs ist nicht eingerichtet; oder byd_hvs läuft, aber die Modul-Sensoren fehlen (Option „Module
  zusammenfassen“ einschalten); oder die Sensoren sind da und liefern gerade nichts (Akku erreichbar? Nach einem
  Neustart ein paar Minuten warten). Admins bekommen einen Link direkt zu byd_hvs, alle einen Link auf die Anleitung.
  Wer `modules` oder `towers` selbst angibt, sieht den bisherigen Text. 12 Sprachen.
- **Neu – Akku-Info nennt den fehlenden Balancing-Sensor:** Fehlt „Tower … Balancing Status“ (bei byd_hvs ab Werk
  deaktiviert), steht das für Admins unten in der Akku-Info, mit dem Namen des Sensors und Link zu byd_hvs. Die Zeile
  „Zellen im Ausgleich“ zeigt dann „–“ statt „0“.
- **Neu – Akku-Info der neuen Ansicht: „Steuerung nicht eingeschaltet“ (PV-Auswertung 0.9.5):** Gibt es die Helfer
  der Akku-Steuerung, die Akku-Karte hat aber kein `control:`, steht das für Admins in der Akku-Info. Mit
  `control: false` sagt man der Karte, dass die Steuerung hier nicht gewünscht ist – dann bleibt der Hinweis weg. Hat
  die Reiter-Karte einen eigenen Reiter „Steuerung“, kommt er nicht.
- **Neu – „Karte hinzufügen“ trägt den Trend ein:** Gibt es den Kennzahl-Sensor
  `sensor.akku_schwachste_zelle_abweichung`, steht der Trend (90 Tage) gleich in der Vorgabe – bei „Akku-Zellen“,
  „Akku Neo“ und „Reiter Neo“.
- **Neu – Ein-Klick-Links in der Doku:** Links mit ↗ springen direkt an die richtige Stelle im eigenen Home Assistant
  (My Home Assistant): Marketplace-Eintrag der Karten und von byd_hvs, Einrichtung von byd_hvs und der
  Begleit-Integration, Optionen von byd_hvs, Ressourcen, Helfer – und hinter jedem der 34 Blueprints „↗ importieren“.
  Der Weg von Hand steht weiter daneben. Für die Begleit-Integration gibt es keinen Marketplace-Link: Sie steht nicht
  im Katalog, und was der Link dann tut, ist nicht belegt.
- **Neu – Schnellstart „In drei Stufen“** (README und Anleitung, deutsch und englisch): Anzeigen · Mehr Daten ·
  Steuern, je mit Häkchenliste. Dazu der Abschnitt **„Updates: Karten kommen von selbst, Blueprints und Helfer
  nicht“** – was der Marketplace aktualisiert und wie man Blueprints und Helfer erneuert.
- **Geändert – Anzeige-Name:** Das Paket heißt im Marketplace bzw. in HACS jetzt **„HA BYD HVS/HVM Logger – Karten“**
  (bisher ohne „– Karten“), damit man es von der Begleit-Integration unterscheidet. Die Suche nach „BYD HVS/HVM
  Logger“ findet es wie bisher. Ab wann der Marketplace den neuen Namen zeigt, ist nicht geprüft.
- **Geändert – „Ressource prüfen“ ist kein Einbau-Schritt mehr:** Der Marketplace trägt die Ressource selbst ein. Der
  Handgriff steht jetzt unter „Wenn etwas nicht klappt“ („custom element doesn't exist“).
- **Neu – Laden & Halten hält bei höchstens 95 % („Höchste Notstromreserve“):** Ein GEN24 hat als Notstromreserve 30,
  50 und 95 % angenommen und alles darüber abgelehnt; mit Ziel 100 % wurde der Akku nach dem Laden gar nicht gehalten.
  Ob 95 % bei jedem Gerät gilt, ist nicht belegt.
  - Der Blueprint schreibt nie mehr als die „Höchste Notstromreserve“ (neue Eingabe, Vorgabe 95 %, 50–100 %). Liegt
    das Ziel darüber, wird bis zum Ziel geladen und bei 95 % gehalten; der Akku entlädt sich danach bis dorthin. Die
    Meldungen sagen das. Gilt auch für „Nur halten“ bei einem Ladestand über 95 % und für den Zeitplan.
  - Karte: neue Feineinstellung „Höchste Notstromreserve“ bei Laden & Halten. Mit einer Automation aus einem älteren
    Blueprint fehlt nur diese Zeile, die übrigen Feineinstellungen bleiben.
  - Karte: Hinweis bei einem Ziel über der Grenze – in der Rückfrage vor dem Start, in der Detailansicht von Laden &
    Halten und Zeitplan (neue Ansicht) und beim Ändern eines Zeitfensters. Starten und Übernehmen bleiben möglich.
    12 Sprachen.
  - Wer die Grenze anhebt und einen Wert über 95 % nicht durchbekommt, liest die mögliche Ursache in der Meldung
    „Achtung: Die Notstromreserve wurde nicht auf … % gesetzt“. Bis 95 % bleibt der Text wie bisher.
  - **Zu tun:** Blueprint `fronius_akku_laden_halten.yaml` neu importieren. Die Karte kommt von selbst, der Blueprint
    nicht – mit dem alten wird bei Ziel 100 % weiter unter Umständen nicht gehalten.
- **Neu – Reserve nachführen stellt nie über 95 %:** Neue Eingabe „Höchste Reserve“ (Vorgabe 95 %) für Startwert und
  Anheben. Das Zurückstellen der Reserve von vorher bleibt, wie es war. Die Entlade-Bremse braucht keine Grenze: Sie
  hebt die Reserve nur bei einem Ladestand bis höchstens 50 %.
- **Doku – Fronius-Integration nicht deaktivieren, solange ihr Schutz an ist** (Fronius-Anleitung, „Wenn Home
  Assistant ausfällt“): Sonst springt der Steuermodus 60 Minuten nach dem Schreiben auf „auto“ zurück.
- **Geändert – Meldungen von Laden & Halten und Akku-Steuerung:** Ohne eigene Aktion unter „Meldung“ stehen Fehler
  („Achtung …“, „nicht gestartet“) als eigene Meldung in der Seitenleiste (`akku_laden_halten_fehler`,
  `akku_steuerung_fehler`) und bleiben, bis man sie schließt. Bisher ersetzte die nächste Meldung sie („Hält …“,
  „beendet“, „korrigiert“), sodass eine Warnung leicht unterging.
- **Behoben – Link in Meldungen bei Adressen mit `#`:** Steht unter „Link in der Meldung“ eine Adresse mit Reiter
  (z. B. `/lovelace/pv#steuerung`), hing `?aks=…` bisher hinter dem `#`; der Link öffnete dann nur die Seite, nicht die
  Funktion. Jetzt steht es davor (`/lovelace/pv?aks=full#steuerung`). Betrifft Vollladen-Wächter, Laden & Halten und
  Wochenbericht, deutsch und englisch. Adressen ohne `#` bleiben gleich.
- **Beim Aktualisieren:**
  1. Karten im Marketplace aktualisieren und die Seite einmal neu laden.
  2. Die Blueprints `fronius_akku_laden_halten.yaml`, `fronius_akku_steuerung.yaml`, `fronius_akku_vollladen.yaml`,
     `akku_wochenbericht.yaml` und – wer sie nutzt – `akku_reserve_nachfuehren.yaml` (bzw. `…_en.yaml`) erneuern: von Hand kopierte Dateien neu kopieren und unter
     Entwicklerwerkzeuge → YAML „Automationen“ neu laden; über einen Link importierte Blueprints mit ⋮ → „Blueprint
     erneut importieren“. Wer unter „Meldung“ eine eigene Aktion eingetragen hat (z. B. Push), bekommt weiter jede
     Meldung dorthin; daran ändert sich nichts.
  3. Neue Helfer gibt es nicht.
  4. Wer die Blueprints bisher von Hand kopiert hat, bleibt dabei: Ein Import über die neuen Links legt den Blueprint
     ein zweites Mal an (Ordner `jdeixi/`), und die bestehenden Automationen hängen weiter am alten.
- **Doku:** Fronius-Anleitung (Laden & Halten, Zeitplan, Import-Links) und Anleitung (Hinweise, drei Stufen, Updates,
  neue Zeilen unter „Wenn etwas nicht klappt“), README, deutsch und englisch. Neu: `tools/doku_links.py` schreibt die
  Import-Links aus der Dateiliste und prüft beim Bauen jeden My-Link und jeden Sprung auf eine Überschrift – auch die
  Sprünge aus den Karten.
- Geprüft: Simulation `dev/akku-steuerung/test_laden_halten.py` 28 Abläufe, deutsch und englisch (neu: Ziel 100 % an
  einem Wechselrichter, der mehr als 95 % ablehnt – geladen bis 100 %, gehalten bei 95 %, keine Fehlermeldung; voller
  Akku und „Nur halten“ bei 97 %; Grenze auf 100 % angehoben und abgelehnt – Hinweis in der Meldung; Feineinstellung
  vor Eingabe, Unsinn im Helfer; Nachholen nach Neustart und im Takt; Schreiben scheitert bei 50 % ohne den Hinweis;
  Fehler als eigene Meldung); `test_feinwerte.py` deutsch und englisch (Karte und Blueprint rechnen die neue
  Feineinstellung gleich); Reserve nachführen: 6 Abläufe zur neuen Grenze (Startwert 100 % → 95 %, Einschalten bei
  98 %, Grenze 100 % und 30 %, Zurückstellen auf 98 % bleibt, üblicher Fall unverändert) und die 22 bisherigen; `test_blueprint.py` 14 Abläufe; `test_knoepfe.py` 17 Prüfungen (neu: Link mit und ohne `#`,
  mit und ohne `?`, je Blueprint). Karte auf der Testseite: klassisch und neue Ansicht, Deutsch,
  Englisch, schmal, dunkles Design; bei Ziel 95 % und bei „nur halten“ mit 60 % erscheint kein Hinweis; mit einer
  Automation aus einem älteren Blueprint fehlt nur die Zeile „Höchste Notstromreserve“.
  Hinweise „was fehlt“ auf der Testseite: ohne byd_hvs, ohne Modul-Sensoren, Sensoren ohne Werte, ohne
  Balancing-Sensor (ein und drei Türme), Deutsch und Englisch, schmal und dunkel; neue Ansicht mit, ohne und mit
  `control: false`. Vorgabe für „Karte hinzufügen“ mit und ohne Kennzahl-Sensor und Helfer durchgerechnet.
  Doku-Links: 34 von 34 Blueprints mit Import-Link, alle 140 Sprünge auf Überschriften treffen; Gegenproben mit
  umbenannter Überschrift, falscher Domain und Link ins Leere schlagen an.
- In einem echten Home Assistant 2026.12.0 (seit 07.12.2026; Fronius GEN24, BYD HVS): Karten und die fünf Blueprints
  eingespielt, alle Automationen laden ohne Fehlermeldung, „Höchste Notstromreserve“ (95 %) steht in der aufgelösten
  Automation und in den Feineinstellungen der Karte; der Link „byd_hvs öffnen“ landet auf der Seite von byd_hvs. Der
  Dialog „Karte hinzufügen“ ist in einem Test-Home-Assistant 2026.11.3 geklickt: Bei „Reiter Neo“ stehen Trend,
  Steuerung und der Reiter „Steuerung“ in der Vorgabe.
- Noch nicht geprüft: ein Lauf von Laden & Halten mit dem neuen Blueprint an einem echten Wechselrichter – auch nicht
  an einem, der 100 % ablehnt. Ebenso nicht in einem echten Home Assistant angeklickt: die Links mit ↗ (belegt sind
  Kennung und Parameter aus der Liste von My Home Assistant und der Ablageort importierter Blueprints aus dem
  Quelltext von Home Assistant). Ob der Marketplace den neuen Namen schon zeigt, ebenfalls nicht.

## Grobkalibrierung im BMS-Log, Heatmap-Ersparnis wie die Statistik, Hinweise bei fehlenden Helfern und fehlender Begleit-Integration · Akku-Zellen 0.25.0 · Akku-Steuerung 0.25.0 · MPPT-Heatmap 0.8.2 · PV-Auswertung 0.9.4 · Begleit-Integration 0.7.1 · Paket 1.29.0
- **Neu – BMS-Log, Grobkalibrierung:** „SOC calibration rough“ (Code 8) wird jetzt entschlüsselt wie die
  Feinkalibrierung: Ladestand vorher → Ziel („SOC 50 → 21 %“), Spannungen, Strom, höchste/tiefste Zelle, Temperaturen.
  Bisher standen dort nur die Rohbytes. Sie bleibt über 90 Tage hinaus in der Liste, und „Monate“ zeigt eine eigene
  Spalte „Grobkalibrierung“, wenn es welche gab. Schon gespeicherte Einträge entschlüsselt Skript bzw. Integration
  beim nächsten Start nachträglich. „Letzte Kalibrierung“ und „in 30 Tagen“ zählen weiter nur Feinkalibrierungen.
  Geprüft an den Logs von zwei HVM-Türmen aus dem Forum (je zwei Grobkalibrierungen): alle Werte gleich wie in Be
  Connect. Eine eigene Datenbank ohne Grobkalibrierung bleibt unverändert.
- **Neu – Akku-Info:** eigene Zeile „Parameter-Tabelle (PT)“ unter der Firmware von BMU und BMS (von byd_hvs,
  `sensor.byd_param_t`, dort „Param T“), auch in „Als Text kopieren“. Wunsch aus dem Forum.
- **Neu – Akku-Steuerung:** Fehlt einer der eingetragenen Helfer (`input_select.akku_modus`,
  `input_number.akku_ladeleistung`, `…_ziel_ladestand`, `…_hochstdauer`, `input_datetime.akku_steuerung_ende`), zeigt
  die Karte oben einen gelben Kasten: welche Helfer fehlen, dass sie ohne das Helfer-Paket und eine Automation aus
  `fronius_akku_steuerung.yaml` nichts steuert, und ein Link auf die
  [Fronius-Anleitung](fronius-gen24/README.md#einbau) (englisch: Installation). „Jetzt beenden“ bleibt dann weg.
  Bisher sah die Karte ohne Helfer nur leer aus (kein Modus gewählt, Regler ohne Werte), etwa nach „Karte hinzufügen“
  ohne den Fronius-Teil. Gilt auch in der neuen Ansicht (Reiter „Akku“ mit `control`, Reiter „Steuerung“). 12
  Sprachen.
- Geprüft auf der Testseite: klassische Karte (Deutsch, Englisch, schmal), neue Ansicht, dunkles Design; mit Helfern
  erscheint kein Kasten.
- **Neu – Akku-Info, Hinweis auf die Begleit-Integration:** Ist sie nicht geladen (nicht installiert oder nicht unter
  Geräte & Dienste hinzugefügt), steht unten in der Akku-Info ein gelber Hinweis: ohne sie kein Knopf „BMS-Log“ und
  kein Verlauf, die zwei Schritte und ein Link auf die Anleitung. Nur für Admins, 12 Sprachen. Bisher fehlte der Knopf
  einfach, ohne Grund.
- **Neu – Kartenauswahl (PV-Auswertung Neo 0.9.4):** Gibt es die Helfer der Akku-Steuerung schon
  (`input_select.akku_modus`), trägt „Reiter Neo“ beim Hinzufügen über „Karte hinzufügen“ die Steuerung im Reiter
  „Akku“ (`control:`, dieselben Einträge wie bei der Akku-Steuerung seit 0.18.1) und den Reiter „Steuerung“ gleich
  ein, „Akku Neo“ `control:`. Ohne Helfer bleibt es bei der einen Zeile. Bestehende Karten ändern sich nicht.
- **Geändert – Heatmap „Ersparnis“ (MPPT-Heatmap 0.8.2, PV-Auswertung 0.9.4):** Summe im Zeitraum und Tagessumme (beim
  Darüberfahren) ziehen jetzt die Netzladung des Akkus ab, zum Preis der Stunde, in der geladen wurde; ein Tag zählt
  nie unter 0 €. Damit zeigen Heatmap und Statistik (Balken, klassische Karte, Tagesansicht) dieselbe Ersparnis.
  Bisher zählte die Heatmap jede Stunde für sich ab 0 €, an Netzladetagen lag ihre Summe deshalb höher. Die Felder und
  ihre Farben bleiben, wie sie sind (jede Stunde für sich), Kosten und Ertrag ändern sich nicht. Klassische Karte und
  neue Ansicht rechnen dafür mit derselben Funktion. Vorschlag von tsrz (GitHub-Issue #1).
- **Heatmap, neu dazu:** An Netzladetagen steht beim Darüberfahren, wie viel abgezogen wurde, z. B. „Tag 1,45 €
  (Netzladung −1,34 €)“ (neue Ansicht: „· Netzladung −1,34 €“). Der Hinweis unter der klassischen Karte erklärt es. 12
  Sprachen.
- **Heatmap, Stunden mit negativem Bezugspreis** (dynamische Tarife) zählen in der Summe jetzt mit, wie in der
  Statistik; bisher fielen sie als Fehlwert heraus. Ihre Felder erscheinen weiter grau.
- **Behoben – Heatmap, Zeitumstellung im Herbst (MPPT-Heatmap 0.8.2):** Die Stunde 02–03 Uhr gibt es an diesem Tag
  zweimal. Bisher zählte nur die zweite; die erste fehlte in Feld und Summe (Ertrag, Ersparnis und Kosten, klassisch
  und neue Ansicht). Jetzt zeigt das Feld beide Stunden zusammen. In € rechnet die Karte jede der zwei Stunden für
  sich, mit ihrem eigenen Preis und ihrer eigenen Netzladung, wie die Statistik. Alle anderen Felder bleiben gleich.
  Im Frühjahr gibt es die Stunde 02–03 Uhr nicht; daran ändert sich nichts.
- **Heatmap, geprüft:** nachgestellt mit einem Zähler und `tarife`, HT/NT, EDF Tempo mit 6 Zählern und dynamischem
  Preis an je 527 Tagen: Tagessumme der Heatmap = Statistik auf 1 Cent, angezeigte Summe und Tagessummen (klassisch
  und neue Ansicht) ebenso; jede Stunde der Felder sowie Kosten und Ertrag gleich wie 1.28.0 (bis auf das Feld der
  doppelten Stunde). Zeitumstellung nachgestellt mit Netzladung in der ersten und Entladen in der zweiten Stunde, beim
  dynamischen Preis zu 0,08 und 0,34 €: Ersparnis, Kosten und Bezug des Tages = Statistik. Mit echten Daten (ein
  Zähler, `tarife`): 2026 bis gestern 1.835,78 € → 1.815,57 € (Statistik 1.815,56 €), November 51,85 € → 47,13 € (=
  Statistik), 41 Tage mit Netzladung, an 10 davon jetzt 0,00 €; am 25.10.2026 Ersparnis 1,50 € → 1,61 € (= Statistik),
  Bezug im Feld 02–03 Uhr 0,50 → 0,58 kWh.
- **Doku (Fragen aus dem Forum):** „Was erscheint wann“ zur neuen Ansicht (Anleitung, guide, PV-Karten, Hinweis in der
  README), beim Einbau der Begleit-Integration steht jetzt, wann ein Neustart nötig ist (über den Marketplace beim
  ersten Installieren nicht, über HACS und nach jedem Update schon), Fehlerbehebung: „Knopf BMS-Log fehlt“ neu, dazu
  „Neue Ansicht: keine Akku-Steuerung, kein Reiter Steuerung“.
- **Beim Aktualisieren:** Karten wie immer, keine neuen Helfer, für die Karten kein Neustart. Die Grobkalibrierung
  braucht die Begleit-Integration 0.7.1 (Marketplace → aktualisieren → Home Assistant neu starten) bzw. das neue
  `bmslog/byd_bmslog.py`.

## Tageslogs im Format des BYD-Loggers · Archiv-Skript 1.6.0 · Begleit-Integration 0.7.0 · Paket 1.28.0
- **Neu (optional, Standard aus):** Der Nachtlauf des Tagesarchivs schreibt den Vortag auf Wunsch zusätzlich mit
  **jeder Abfrage** (etwa alle 20 s statt alle 2 Minuten) als Dateien in einen Ordner deiner Wahl. Sie sind aufgebaut
  wie die Tageslogs des „BYD-Logger mit Ladeleistungsbegrenzung“: `JJJJMMTT_BATT.log`, `JJJJMMTT_BYD_BMS1.log`
  (Ladestand mit Kommastelle, Leistung, Spannung, Strom, Temperatur min/max, Modul-Mittel, jede Zelle) und
  `JJJJMMTT_BYD_BMS1_SEC.log` (Ausgangsspannung, Zählerstände, Ausgleich je Zelle). So bleibt der feine Verlauf, den
  HA nach etwa 10 Tagen löscht.
- **Zusatzdatei** `JJJJMMTT_BYD_BMS1_HA.log`: was HA mehr weiß als das Logger-Format, mit denselben Zeilen und
  Zeitstempeln (jeder Temperaturfühler, SOH, Zustand und Fehlernummer des BMS, Nummer der tiefsten/höchsten Zelle).
- **Einschalten:** Begleit-Integration 0.7.0 → Konfigurieren → „Tageslogs – Ordner“. Den Ordner muss es geben, z. B.
  eine in HA eingebundene Freigabe (`/share/<Name>`); `/config/byd_hvs_logger/tage` wird von selbst angelegt. Gleich
  nach dem Speichern kommen die letzten 9 Tage, danach jede Nacht der Vortag. Neuer Knopf „Tageslogs von heute
  schreiben“ für den laufenden Tag bis jetzt. Als Skript: `--logs ORDNER` und `--logs-today`.
- **Sicher gebaut:** Dateien, die nicht von hier stammen (z. B. vom BYD-Logger selbst), werden nie überschrieben. Ein
  Zielordner außerhalb von `/config/byd_hvs_logger/` wird nie von selbst angelegt, damit eine nicht verbundene
  Freigabe auffällt; dann gibt es eine Meldung, stündlich einen neuen Versuch, und die Tage werden nachgeholt. Lag der
  Ordner zuletzt auf einem eingebundenen Netzwerkspeicher und ist der gerade nicht eingehängt, wird nichts in den
  leeren Ordner geschrieben, den HA dann zurücklassen kann. Unter `/config/www` wird nichts geschrieben. Das
  Tagesarchiv selbst hängt nicht an den Tageslogs und ist ohne die Option Byte für Byte wie bisher.
- **Lange unveränderte Werte:** HA löscht nach der Aufbewahrungszeit auch den letzten Stand eines Sensors, der sich
  seither nicht geändert hat (Akku im Winter in Ruhe: Leistung 0, gleiche Temperatur). Die Integration nimmt dann den
  Zustand, den HA gerade zeigt, wenn er schon vor dem Zeitpunkt so war, sonst den Stand vom Ende des Vortags.
- **Unterschiede zum BYD-Logger:** etwa 20 s statt ~11 s Takt, Ausgleichs-Worte 11 und 12 auf 0, FWA = FWB, Zeit als
  Ortszeit ohne Zone wie beim Logger. Rund 6 MB je Tag. In der Kopfzeile steht die Seriennummer des Akkus, wie beim
  Logger: die Dateien nicht öffentlich teilen.
- **Grenzen:** bisher nur HVS mit einem Turm (für HVM/HVL und mehrere Türme fehlt eine Vorlage aus dem Logger), nur
  SQLite, in der Integration nur, wenn sie das Archiv selbst schreibt.
- **Geprüft:** Aus den Rohwerten eines echten Tages (02.12.2026, 4.309 Abfragen) entstehen Skript und Integration
  Byte für Byte dieselben Dateien; der Aufbau wurde mit 301 Tagen echter Logger-Dateien verglichen. Der BYD-Logger
  lädt einen so geschriebenen Tag über „Logdatei laden“ (getestet mit dem 02.12.2026 einer HVS 12,8; die Zusatzdatei
  lag im selben Ordner). Im laufenden Home Assistant: 8 Tage in 22 Sekunden auf eine eingebundene NAS-Freigabe.
- **Noch nicht im laufenden Home Assistant gesehen** (nur in den Tests): der Nachtlauf, der die Dateien „bis jetzt“
  durch den ganzen Tag ersetzt, und eine Freigabe, die nicht verbunden ist. Der Byte-Vergleich lief unter Python 3.9;
  unter dem Python von Home Assistant ist er nach einer letzten Korrektur an der Rundung von `Uc_av` (genau halbe
  Millivolt) noch nicht wiederholt.

## Laufende Stunde und Netzladen · PV-Statistik 0.7.1 · PV-Auswertung 0.9.3 · Paket 1.27.1
- **Behoben – laufende Stunde (mehrere Netz-Zähler):** In der Tagesansicht der neuen Ansicht nahm die laufende Stunde
  (und die eben fertige, bis die Karte nach höchstens 10 Minuten neu lädt) den Preis-Sensor des letzten Netz-Zählers,
  bei EDF Tempo z. B. den roten Spitzenpreis an einem blauen Tag. Jetzt gilt der heutige Preis der Zähler, die in dieser
  Stunde gezählt haben (aus den 5-Minuten-Werten); hat keiner gezählt, der Zähler, der zuletzt gezählt hat. Nach einem
  Tarifwechsel (Tempo 06:00 und 22:00) stimmt der Preis, sobald ein Zähler seit dem Wechsel gezählt hat (die vorige
  Stunde wäre hier falsch). Ebenso der Balken „heute“ vor der ersten fertigen Stunde des Tages. Gemeldet von tsrz
  (GitHub-Issue #1).
- **Behoben – Netzladen bei Stundenpreisen:** Lädt der Akku aus dem Netz, rechneten Balken und klassische Karte diese
  Ladung mit dem Preis der Stunden mit eigenem Strom gegen die Ersparnis, also bei Tempo nachts billig geladen, aber mit
  dem Tagpreis abgezogen. Jetzt mit dem Preis ihrer Stunde. Im nachgestellten Tempo-Fall lag ein Ladetag bisher bis
  5,27 € zu niedrig.
- **Geändert – Tagesansicht der neuen Ansicht rechnet wie die Balken:** Ersparnis = (Verbrauch − Netzbezug) × Preis +
  Einspeisung, Netzkosten = ganzer Netzbezug × Preis. Bisher zählte die Tagesansicht die Entladung des Akkus voll als
  Ersparnis, auch wenn er nachts aus dem Netz geladen hatte, und als Netzkosten nur den Netzbezug fürs Haus. Balken,
  klassische Karte und Akku-Bilanz haben das Netzladen immer abgezogen. An Tagen mit Netzladen zeigt die Tagesansicht
  deshalb jetzt weniger Ersparnis und mehr Netzkosten, sonst ändern sich nur Cent-Beträge; danach stimmt sie mit dem
  Balken desselben Tages überein.
- **Unverändert:** Balken, klassische Karte, Heatmap und Akku-Bilanz mit einem Netz-Zähler und Festpreis oder `tarife`
  rechnen genau wie in 1.27.0 (geprüft mit echten Daten über 1.470 Tage). Heatmap und Akku-Bilanz hatten die Lücke der
  laufenden Stunde nicht (sie rechnen nur mit fertigen Stunden). Die Heatmap rechnet weiter jede Stunde für sich: dort
  zählt Netzladen nur bei den Kosten, ihre Ersparnis liegt an Netzladetagen über den Balken.

## Bezugspreis je Stunde auch in PV-Statistik und Heatmap · PV-Statistik 0.7.0 · MPPT-Heatmap 0.8.0 · PV-Auswertung 0.9.2 · Akku-Bilanz 0.3.1 · Paket 1.27.0
- **Neu:** PV-Statistik, MPPT-Heatmap (Ersparnis/Kosten) und die Tagesansicht der neuen Statistik rechnen bei mehreren
  Netz-Zählern (z. B. Hoch-/Niedertarif, EDF Tempo) oder einem Bezugspreis-Sensor ohne `tarife` (z. B. Tibber,
  Nordpool) mit dem Bezugspreis jeder Stunde, genau wie die Akku-Bilanz seit 1.24.0. Bisher galt bei mehreren Zählern
  der Preis-Sensor des letzten Zählers für den ganzen Bezug, mit seinem heutigen Wert an allen Tagen (bei Tempo z. B.
  der rote Spitzenpreis an einem blauen Sonntag).
- **So rechnen die Karten:** Netzkosten = Bezug jeder Stunde × Preis dieser Stunde. Ersparnis in der PV-Statistik =
  selbst genutzter Strom des Tages × Bezugspreis des Tages, gewichtet nach den Stunden mit eigenem Strom, + Einspeisung
  × Einspeisetarif (weiter je Tag). Heatmap: jede Stunde mit ihrem Preis. Neue Tagesansicht: je 5 Minuten mit dem
  Preis der Stunde. In den klassischen Karten steht unter der Grafik, woher der Preis kommt (Kosten-Statistik je
  Netz-Zähler, Stundenmittel des Preis-Sensors oder heutiger Preis je Zähler).
- **Laden:** Die PV-Statistik holt die Stundenwerte im Hintergrund in Stücken von drei Monaten; bis sie da sind, steht
  „Bezugspreise je Stunde werden geladen …“ statt der Euro-Werte (in der neuen Ansicht fehlen die Euro-Kacheln so
  lange). Beim Aktualisieren lädt sie nur die letzten 35 Tage neu.
- **Ein Preis-Code für alle:** Akku-Bilanz, PV-Statistik und Heatmap nutzen jetzt denselben Code für den Preis je
  Stunde (beim Bauen in jede Karte eingesetzt, jede Karte bleibt eine Datei ohne Abhängigkeiten). So können sie nicht
  mehr auseinanderlaufen.
- **Akku-Bilanz 0.3.1:** Bei mehreren Zählern nimmt eine Stunde ganz ohne Netzbezug jetzt den Zähler, der um diese
  Uhrzeit meist zählt und an diesem Tag auch gezählt hat (bei Tempo die Farbe des Tages). Bisher galt dieselbe Uhrzeit
  am nächsten ähnlichen Tag, und der konnte eine andere Farbe haben. In allen anderen Fällen rechnet sie auf den Cent
  wie 0.3.0.
- **Unverändert:** Mit einem Netz-Zähler und Festpreis oder Preis-Sensor mit `tarife`, mit `price_import` in der
  Karte oder mit mehreren Zählern mit demselben Preis rechnen alle Karten genau wie bisher.
- **Grenzen:** Stunden ganz ohne Netzbezug kennen ihren Preis nicht. Bei mehreren Zählern hilft der Zähler des Tages
  (siehe oben); ohne jeden Restbezug in Akku-Stunden lag die Ersparnis im nachgestellten Tempo-Fall übers Jahr 0,7 % zu
  hoch, in einzelnen Monaten bis 6 %. Bei einem Stundenpreis-Sensor ohne Langzeitstatistik schätzt die Karte diese
  Stunden aus derselben Uhrzeit an einem ähnlichen Tag; die Netzkosten stimmen, die Ersparnis ist eine Schätzung (im
  Test übers Jahr 3 % zu hoch, in einzelnen Monaten bis 15 %; vorher 21 % zu niedrig).
- **Danke** an [tsrz](https://github.com/tsrz) für den Hinweis
  ([Issue #1](https://github.com/jdeixi/ha-byd-hvs-hvm-logger/issues/1)).
- **Geprüft:** Nachgestellte Anlage mit 6 Tempo-Zählern und Kosten-Statistik (20 Wh Restbezug in Akku-Stunden):
  Netzkosten und Ersparnis in PV-Statistik, Heatmap und Tagesansicht jede Stunde mit dem wahren Preis (vorher etwa
  dreimal zu hoch: 5.326 € statt 1.797 € Ersparnis in 18 Monaten; ein blauer Sonntag in der Tagesansicht 1,15 € statt
  5,49 € Netzkosten). Hoch-/Niedertarif ohne Kosten-Statistik: genau
  (vorher 21 % zu niedrig). Stundenpreis-Sensor mit Stundenmitteln: genau. An einer echten Anlage mit einem Zähler und
  `tarife`: PV-Statistik an 1.470 Tagen und Heatmap in jeder Stunde 2025/2026 gleich wie vorher.

## Prüfstand, Fahrplan, Winter-Schonung und Wochenbericht · Akku-Steuerung 0.24.0 · Paket 1.26.0
- **Prüfstand** (vorher „Rückblick“, im Fenster „Automatiken“ und auf der Seite „Steuerung“): je Automatik eine Leiste der
  letzten 7 Tage (eingegriffen, hätte eingegriffen, Warnung, aus) und ein Urteil in einem Wort – „greift ein“, „bereit“,
  „entscheiden“ (hätte eingegriffen, beobachtet seit mindestens 3 Tagen), „sammelt noch“, „wartet“, „prüfen“ (Warnungen)
  oder „aus“; oben eine Zusammenfassung. Ein Tipp öffnet die Funktion mit einer Kurve: Ladestand und Notstromreserve der
  letzten 7 Tage mit einem Punkt je Eingriff, bei Reserve nachführen auch die Reserve, die es auf „Aktiv“ gesetzt hätte.
  Die Kurve kommt aus der Statistik und dem Verlauf von Home Assistant.
- **Stellschrauben** (Seite „Steuerung“): Steuermodus, Notstromreserve, Netz-Ladeleistung und Ziel am Zähler als Kacheln,
  jeweils mit der Funktion, die sie gerade hält. Gelb, wenn sie von außen umgestellt wurden.
- **Fahrplan** (Seite „Steuerung“, `timeline: false` blendet ihn aus): Ladestand der letzten 12 Stunden und Prognose für
  die nächsten 24 aus Verbrauch je Uhrzeit und Solarprognose, mit Reserve, Sonne und den Eingriffen aus dem Prüfstand;
  darunter „Demnächst“. „Laden & Halten planen“: Ziel und „Halten bis“ mit dem Finger ziehen (oder Pfeiltasten), die
  Karte zeigt Dauer, Netzstrom und – mit einem Strompreis in €/kWh oder €/MWh in den Energie-Einstellungen – die Kosten.
  „Plan starten“ trägt die Werte ein und öffnet die Rückfrage von Laden & Halten; gestartet wird erst dort. Planen geht
  nur, solange nichts lädt oder hält.
- **Am Handy:** In der Ansicht einer Funktion wechselt Wischen zur nächsten; die Feineinstellungen öffnen sich als Blatt
  von unten; wichtige Knöpfe vibrieren kurz (Ereignis `haptic` der HA-App). Adressen mit `?aks=<Funktion>` (z. B.
  `?aks=full`, `?aks=rev`) öffnen gleich diese Funktion – so nutzen es die Links in den Meldungen.
- **Vollladen aussetzen:** „Diese Nacht aussetzen“ in der Karte setzt den neuen Helfer
  `input_datetime.akku_vollladen_aussetzen` auf 24 Stunden später, „Doch nicht aussetzen“ nimmt es zurück. Bis dahin startet
  und erinnert der Vollladen-Wächter nicht, er schreibt nur „fällig …, ausgesetzt bis …“ ins Logbuch. Eine ausgesetzte
  Nacht zählt nicht als Versuch. Der Zeitplan setzt wegen eines ausgesetzten Vollladens nicht mehr aus (neue Eingabe).
- **Vorankündigung des Vollladens** (nur „Aktiv“): Standard 3 Stunden vor der Prüfzeit kommt eine Meldung, wenn in dieser
  Nacht wirklich geladen würde (`{{ anlass }}` = `vorschau`). Eingabe „Vorankündigung“, 0 = aus.
- **Neu: Blueprint „Winter-Schonung“** (`fronius_akku_winter_schonung.yaml`, braucht Laden & Halten): Liegt der Akku fast
  leer (höchstens 5 %) und die tiefste Zelle 6 Stunden unter 3,00 V, startet sie Laden & Halten – kurz auf 10 % laden und
  24 Stunden halten. Schreibt nie selbst in den Wechselrichter, setzt aus bei laufendem Laden & Halten, Akku-Modus nicht
  „Automatik“, Stromausfall, Eingriff der Kalibrierhilfe oder fälligem Vollladen. In der Karte unter „Zellschutz“ mit
  Status („unter 3,00 V seit … · lädt um …“) und Feineinstellungen. Steht nach dem Anlegen auf „Aus“. Nachgerechnet an
  einer HVS mit schwachem Modul: 2 solche Fälle in gut 10 Monaten; ob langes Liegen fast leer der Zelle schadet und ob
  10 % genügen, ist nicht belegt – vor „Aktiv“ den Hersteller fragen.
- **Neu: Blueprint „Akku – Wochenbericht“** (`akku_wochenbericht.yaml`, nicht nur für Fronius): einmal pro Woche (Standard
  Montag 09:00), nur wenn etwas passiert ist – Eingriffe und Warnungen der Automatiken je Tag, Kalibrierungen des BMS,
  Nachladen durch den Wechselrichter und Netzladen (aus dem Ladestand geschätzt, mit Preis-Sensor auch in Geld). Zählt
  laufend im neuen Helfer `input_text.akku_wochenbericht_merker`.
- **Neu: Blueprint „Akku – Knöpfe in Meldungen“** (`akku_knoepfe.yaml`): „Heute nicht“ in der Vorankündigung des
  Vollladens und „Jetzt beenden“ in den Meldungen von Laden & Halten direkt aus der Push-Meldung der App. Nur für
  eingetragene Personen, startet nie etwas, „Jetzt beenden“ gilt höchstens 12 Stunden. Vollladen-Wächter und Laden &
  Halten bieten dafür in der Meldung `{{ knoepfe }}` und `{{ url }}` (neue Eingabe „Link in der Meldung“); ein Beispiel
  steht in der Fronius-Anleitung. Ohne Änderung der Meldung bleibt alles wie bisher.
- **Alle Blueprints:** Kalibrierhilfe, Zeitplan, Lastspitzen und „Spitzen kappen und Einspeisen“ laufen jede Minute; sie
  prüfen jetzt vorab mit einer Bedingung, ob es etwas zu tun gibt. Ein Lauf ohne Arbeit schreibt keinen Eintrag
  „ausgelöst durch Zeitmuster“ mehr ins Logbuch. Alle Blueprints heben 20 Spuren auf (bisher 5). Auch ein Lauf ohne Arbeit
  legt eine Spur an, bei den Minuten-Blueprints reichen die Spuren also nur etwa 20 Minuten zurück; die Blueprints im
  5-Minuten-Takt sind unverändert.
- **Geprüft:** in der Simulation, deutsch und englisch – `test_winter_schonung.py` 25 Abläufe, `test_wochenbericht.py` 9,
  `test_knoepfe.py` 14 Prüfungen, `test_vollladen.py` 15, `test_zeitplan.py` 33; die übrigen Blueprint-Tests, die
  Feineinstellungen (`test_feinwerte.py`) und die Prognose des Fahrplans (`test_fahrplan.mjs`) laufen durch. Die Karte auf
  der Testseite in allen Zuständen der Winter-Schonung, mit Prüfstand, Fahrplan und Feineinstellungen, am Handy und am
  PC. Die Texte gibt es in allen 12 Sprachen. **An einer echten Anlage lief noch keiner der neuen Teile.**
- **Beim Aktualisieren:**
  1. In HACS aktualisieren und die Seite einmal neu laden.
  2. Die Blueprints neu nach `/config/blueprints/automation/ha-byd-hvs-hvm-logger/` kopieren und unter
     Entwicklerwerkzeuge → YAML „Automationen“ neu laden. Bestehende Automationen behalten ihre Eingaben, die neuen
     Eingaben haben Vorgaben. Steht der Vollladen-Wächter auf „Aktiv“, kommt danach 3 Stunden vor der Prüfzeit eine
     Vorankündigung, wenn in dieser Nacht geladen wird; wer das nicht will, stellt in der Automation „Vorankündigung“ auf 0.
  3. Neue Helfer: mit dem Helfer-Paket `fronius-gen24/akku_steuerung_helfer.yaml` neu kopieren und neu starten. Wer die
     Helfer in der Oberfläche anlegt: `input_datetime.akku_vollladen_aussetzen` (Datum und Uhrzeit),
     `input_select.akku_winter_schonung` (Aus / Nur beobachten / Aktiv), `input_text.akku_winter_schonung_merker` und
     `…_winter_schonung_werte` (Höchstlänge 120), `input_text.akku_wochenbericht_merker` (Höchstlänge 255). Ohne sie fehlen
     nur „Diese Nacht aussetzen“, die Winter-Schonung bzw. der Wochenbericht.
  4. Optional: Automationen aus den neuen Blueprints anlegen; die Winter-Schonung bleibt auf „Aus“, bis sie umgestellt
     wird. Für Knöpfe in Push-Meldungen die „Meldung“ von Vollladen-Wächter und Laden & Halten ändern (Fronius-Anleitung,
     „Knöpfe in Meldungen“).

## Vollladen-Wächter zählt ohne Neustart · Paket 1.25.1
- **Blueprint Vollladen-Wächter:** Ein leerer Helfer „Akku zuletzt voll“ (neu angelegt, genau 00:00:00) wurde nur beim
  Start von Home Assistant auf „jetzt“ gesetzt. Wer die Automation anlegte und HA danach nicht neu startete, bekam keine
  Erinnerung und kein Vollladen, solange der Akku nicht von selbst voll wurde. Die Karte zeigte dabei dauerhaft „zuletzt
  voll: noch nicht bekannt – zählt ab jetzt“.
- Jetzt setzt der Wächter einen leeren Helfer auch bei seiner Prüfung alle 10 Minuten, also spätestens 10 Minuten nach
  dem Anlegen. Das gilt nur, wenn der Helfer wirklich leer ist: Fehlt er oder ist er gerade nicht lesbar, schreibt der
  Wächter nichts. Sonst würde er alle 10 Minuten ins Leere schreiben oder einen echten Zeitpunkt durch „jetzt“ ersetzen.
  Alles andere bleibt wie bisher.
- Nicht betroffen ist, wer HA nach dem Anlegen einmal neu gestartet hat oder wessen Akku seitdem von selbst voll war. Ob
  der Helfer noch leer ist, zeigt die Akku-Steuerungs-Karte im Abschnitt „Vollladen“.
- Fronius-Anleitung, „Vollladen-Wächter testen“: Für den Probelauf den Helfer auf eine Uhrzeit ungleich 00:00 stellen.
  Genau 00:00:00 heißt „noch nicht bekannt“ und wird jetzt nach spätestens 10 Minuten durch „jetzt“ ersetzt.
- Neu: `dev/akku-steuerung/test_vollladen.py` – 9 Abläufe in der Simulation, deutsch und englisch (der Blueprint aus
  1.25.0 besteht 4). Die geänderte Automation lief so noch nicht in Home Assistant.
- **Beim Aktualisieren:** den Blueprint `fronius_akku_vollladen.yaml` (englisch `fronius_akku_vollladen_en.yaml`) neu
  importieren. Karten und Helfer unverändert, kein Neustart nötig.

## Ladestand mit Kommastelle · Akku-Steuerung 0.20.0 · PV-Auswertung 0.9.1 · Paket 1.25.0
- **Neu: `soc_decimals`** in der Akku-Steuerung und in der Akku-Karte der neuen Ansicht (`akku-neo-card`): zeigt den
  großen Ladestand mit 0 bis 2 Kommastellen, z. B. „57,4 %“. Volle 100 % stehen immer ohne Komma da. Die Akku-Karte
  gibt die Einstellung an die Akku-Steuerung weiter; zu sehen ist die Zahl dort in der klassischen Ansicht (der Reiter
  „Steuerung“ zeigt keinen großen Ladestand).
- **Neu: `soc_entity` in der `akku-neo-card`:** ein eigener Sensor nur für den großen Ladestand und seine 24-h-Kurve.
  Der Ladestand von byd_hvs kommt in ganzen Prozent; mit dem Ladestand des Wechselrichters (Fronius, 0,1-%-Schritte)
  bekommt die Kommastelle echte Werte. Module, Schätzungen und „Tag abspielen“ rechnen weiter mit `entities.soc`.
- **Unverändert:** Ohne die neuen Einstellungen zeigen beide Karten den Ladestand wie bisher in ganzen Prozent.
- **Geprüft** mit diesen Fassungen in Chrome und Safari (WebKit) mit erfundenen Werten (3,4 / 9,99 / 10 / 98,9 / 99,96 /
  100 %, dazu 98,99 / 99,99 mit zwei Stellen) am Handy und am breiten Bildschirm: Die Seite springt beim Wechsel der
  Zahl nicht, und die Zahl passt überall in voller Größe. Seit dem 05.12. läuft es an einer echten Anlage (GEN24 mit
  HVS, `soc_decimals: 1`).

## Bezugspreis je Stunde in der Akku-Bilanz · Akku-Bilanz 0.3.0 · Paket 1.24.0
- **Neu: Bezugspreis je Stunde.** Bei mehreren Netz-Zählern in den Energie-Einstellungen (z. B. Hoch-/Niedertarif oder
  EDF Tempo mit sechs Zählern) oder einem Preis-Sensor ohne Attribut `tarife` (z. B. Tibber, Nordpool) rechnet die
  Akku-Bilanz den Bezugspreis jetzt je Stunde. Bisher galt bei mehreren Zählern der Preis eines einzigen Zählers für
  den ganzen Bezug, und ein Preis-Sensor ohne `tarife` galt mit seinem heutigen Wert für alle vergangenen Stunden.
- **So funktioniert es:** Grundlage ist die Kosten-Statistik, die Home Assistant im Energie-Dashboard je Netz-Zähler
  führt (`stat_cost` oder der Kosten-Sensor, den HA selbst anlegt). Kosten ÷ kWh ist der Preis, der in dieser Stunde
  wirklich galt, auch wenn er sich später geändert hat; Cent- oder MWh-Preise hat HA dabei schon umgerechnet. Die
  Kosten kommen mit den Abfragen, die die Karte ohnehin macht. Für die Zeit, bevor es diese Kosten gab, gewichtet die
  Karte jeden Zähler mit seinem Preis: dem Stundenmittel des Preis-Sensors, wenn er Langzeitstatistik hat (Einheit
  wird umgerechnet, z. B. ct/kWh), sonst dem Preis, der heute beim Zähler eingetragen ist. Stunden ganz ohne
  Netzbezug nehmen den Preis derselben Uhrzeit am nächsten ähnlichen Tag (Mo–Fr, Sa oder So), ohne feste Tarifzeiten.
  Ein Kosten-Wert aus einer Stunde mit sehr wenig Bezug zählt nur, wenn er grob zu den Preisen des Zählers passt
  (ein Neustart von HA oder die Stundengrenze kann Kosten in die falsche Stunde schieben). Der Reiter „Passt der Akku?“
  rechnet mit denselben Stundenpreisen. Unter der Tabelle steht, woher die Preise kommen und ab wann die Kosten zählen.
- **Unverändert:** Mit festem Preis in der Karte (`price_import`), einem Netz-Zähler mit festem Preis oder einem
  Preis-Sensor mit `tarife` rechnet die Karte genau wie bisher je Tag. Der Einspeisetarif gilt weiter je Tag.
- **Danke** an [tsrz](https://github.com/tsrz) für die Anfrage und den ersten Code
  ([Issue #1](https://github.com/jdeixi/ha-byd-hvs-hvm-logger/issues/1)): Die Gewichtung je Zähler stammt von dort.
- **Geprüft:** An einer echten Anlage (GEN24 10.0 mit HVS, ein Netz-Zähler, Preis-Sensor mit `tarife`) rechnet 0.3.0
  auf den Cent wie 0.2.0. Ohne `tarife` rechnet sie dort über die Kosten-Statistik dasselbe Ergebnis wie mit `tarife`
  (die Kosten dieser Anlage wurden allerdings selbst aus der Tariftabelle nachgetragen). Nachgestellt mit erfundenen
  Werten (`dev/akku-bilanz-stundenpreise.mjs`): EDF Tempo mit sechs Zählern und Preisänderungen, Hoch-/Niedertarif,
  Stundenpreise mit negativen Stunden, Preis-Sensor mit Stundenmitteln in ct/kWh, `price_import_entity`, das alte
  Format der Energie-Einstellungen (`flow_from`), mit und ohne Restbezug in Akku-Stunden, mit verschobenen Kosten und
  Neustarts. Ab Beginn der Kosten-Statistik trifft der gesparte Netzbezug den wahren Wert auf 0,01 % genau, wenn der
  Zähler in Akku-Stunden noch ein paar Wh Bezug zählt (wie beim GEN24); Hoch-/Niedertarif und Stundenmittel treffen
  ihn genau. Mit absichtlich übertrieben vielen Störungen weicht die Summe um 1,3 % ab. Schwach ist der Fall, dass der
  Zähler in Akku-Stunden genau 0 zählt: Dann fehlt bei Tempo die Farbe des Tages (Summe −2,9 %, einzelne Monate bis
  27 %), bei Stundenpreisen ohne Statistik des Preis-Sensors der Preis der Stunde (−1,7 %, Monate bis 17 %). Mit
  festem Preis, `tarife` oder ohne Kosten und Stundenmittel rechnet sie gleich wie 0.2.0. Die Texte gibt es in allen
  12 Sprachen. Bei einer echten Anlage mit mehreren Zählern oder Stundenpreisen ist die Karte noch nicht gelaufen.

## Feineinstellungen in der Akku-Steuerung · Akku-Steuerung 0.19.0 · Paket 1.23.0
- **Neu: Feineinstellungen.** Werte, die bisher nur in der Automation standen, lassen sich jetzt in der Karte ändern:
  aufklappbar unter „Feineinstellungen“ am Ende von Laden & Halten, Vollladen, Reserve nachführen, Sanftes Netzladen,
  Entlade-Bremse, Kalibrierhilfe und Einspeisen, auf der Seite „Steuerung“ wie im Fenster „Automatiken“. Zum Beispiel
  Prüfzeit, Lade- und Endleistung und Abbruch des Vollladens, die Stufen des Sanften Netzladens, die Schwelle der
  Entlade-Bremse, Zeitfenster und Strom der Kalibrierhilfe, die Mindest-Vorhersage beim Einspeisen. Nur für Admins.
- **So funktioniert es:** Die Karte schreibt geänderte Werte als JSON in einen Text-Helfer je Automation
  (`input_text.akku_halten_werte`, `…_vollladen_werte`, `…_reserve_werte`, `…_netzladen_sanft_werte`, `…_entlade_bremse_werte`, `…_kalibrierhilfe_werte`; Einspeisen in seinen
  bisherigen Helfer `input_text.akku_einspeisen_werte`). Steht dort ein Wert, gilt er statt der Eingabe in der
  Automation; einen Wert außerhalb des Bereichs der Eingabe setzt die Automation auf die Grenze. Ohne Helfer oder ohne
  Eintrag gilt wie bisher die Eingabe. „Werte der Automation verwenden“ löscht die Einträge einer Funktion wieder.
  Die Karte liest dazu die Eingaben der Automation; ist der Helfer zu kurz oder fehlt er, sagt sie, welcher.
- **Blueprints:** Laden & Halten, Vollladen, Reserve nachführen, Sanftes Netzladen, Entlade-Bremse, Kalibrierhilfe,
  Zeitplan und „Spitzen kappen und Einspeisen“ lesen die Feineinstellungen (neue Eingabe „Feineinstellungen (Text,
  optional)“ mit passender Vorgabe). Der Zeitplan nimmt die Prüfzeit des Vollladens aus demselben Helfer. Prüfzeit und
  Schwellen wirken auch in den Auslösern von Vollladen, Entlade-Bremse und Sanftem Netzladen; diese sind dafür jetzt
  Vorlagen-Auslöser, die ohne Helfer auslösen wie bisher. Der Vollladen merkt sich Leistung und Höchstdauer beim Start;
  eine Änderung mitten in einer Ladung hält er nicht für einen Eingriff von außen.
- **Laden & Halten:** Die Rückfrage der Karte richtet sich nach der Feineinstellung „Vorher aus dem Netz bis zum Ziel laden“.
- **Geprüft:** Ohne Helfer rechnen alle Blueprints wie vorher, auch mit leerem, kaputtem oder fremdem Inhalt im Helfer.
  Was die Karte schreibt, lesen die Automationen so, wie die Karte es anzeigt (je Funktion kleinster, größter und ein
  Wert dazwischen), die Bereiche der Karte sind die der Eingaben. Testseite auch mit altem Blueprint, ohne Helfer, mit zu
  kurzem Helfer, ohne Vorhersage und als Nicht-Admin. Kompaktansicht, Fenster „Automatiken“ und Seite „Steuerung“ in
  108 Zuständen mit 1.22.1 verglichen: außer dem neuen Block gleich. Die übrigen Blueprint-Tests laufen unverändert durch.
  Die Texte gibt es in allen 12 Sprachen; sie passen am Handy und am PC. An einer echten Anlage (GEN24 10.0 mit HVS)
  eingebaut: Die Automationen laufen, die neuen Auslöser werten ohne Fehler aus und folgen den richtigen Sensoren, alle
  sieben Blöcke zeigen die Werte der Automationen. Ausgelöst haben die neuen Auslöser dort noch nicht, und über die Karte
  wurde dort noch kein Wert geändert.
- **Beim Aktualisieren:**
  1. In HACS aktualisieren und die Seite einmal neu laden.
  2. Die neuen Blueprints nach `/config/blueprints/automation/ha-byd-hvs-hvm-logger/` kopieren und unter Entwicklerwerkzeuge →
     YAML „Automationen“ neu laden. Bestehende Automationen behalten ihre Eingaben, die neue Eingabe hat eine Vorgabe.
  3. Die sechs Text-Helfer anlegen: mit dem Helfer-Paket die Datei `fronius-gen24/akku_steuerung_helfer.yaml` neu
     kopieren und neu starten; wer die Helfer in der Oberfläche angelegt hat, legt sie dort an (Einstellungen → Geräte &
     Dienste → Helfer → Text, **Höchstlänge 120**, Entitäts-IDs wie oben; oder den eigenen Helfer in der Automation unter
     „Feineinstellungen (Text, optional)“ auswählen). Ohne die Helfer bleibt alles wie bisher.
  4. Ohne die neuen Blueprints zeigt die Karte unter „Feineinstellungen“ nur einen Hinweis; sonst ändert sich nichts.

## Kartenauswahl trägt die Helfer ein · Akku-Steuerung 0.18.1 · Paket 1.22.1
- **Korrektur:** Über Dashboard → Karte hinzufügen → „Akku-Steuerung“ legte die Karte nur `mode_entity` an. Dann fehlten
  die Regler für Leistung, Ziel und Höchstdauer, der Ladestand und die Lade-Bremse mit Sanftem Netzladen, Kalibrierhilfe
  und Entlade-Bremse. Jetzt trägt sie die Helfer dieses Pakets ein (`power_entity`, `target_entity`, `duration_entity`,
  `end_entity`, `soc_entity`, dazu `modes` und `compact`), `brake: true` nur, wenn `input_select.akku_lade_bremse` existiert.
  `capacity_kwh` (kommt aus byd_hvs) und `reset_script` (gibt es nur, wenn man es selbst anlegt) trägt sie nicht ein.
- Bestehende Karten ändern sich nicht. Wer die Karte über die Auswahl angelegt hat, ergänzt die Zeilen von Hand
  ([Fronius-Anleitung](fronius-gen24/README.md#einbau), Schritt 5) oder legt die Karte neu an.
- Geprüft auf der Testseite mit und ohne Helfer der Lade-Bremse. Sonst ist die Karte unverändert.
- **Beim Aktualisieren:** Nur die Karte, keine neuen Helfer, kein Neustart.

## Seite „Steuerung“ für die Akku-Steuerung · Akku-Steuerung 0.18.0 · PV-Auswertung 0.8.0 · Paket 1.22.0
- **Neu: Reiter „Steuerung“** in der neuen Ansicht (`type: custom:akku-steuerung-neo-card`, eine Zeile nach dem Reiter
  „Akku“). Alle Funktionen der Akku-Steuerung stehen nach Laden, Reserve, Zellschutz und Netz geordnet auf einer Seite,
  jede mit Zustand und Schalter. Ein Tipp auf den Namen öffnet daneben (am Handy auf einer eigenen Seite) ihre
  Einstellungen und zeigt, was sie braucht, wofür sie Platz macht und was sie bremst. Kommen sich Einstellungen in die
  Quere, steht ein Hinweis in der Liste. Oben steht, was der Akku gerade tut und welche Funktion steuert. Je Funktion
  gibt es die letzten Eingriffe aus dem Logbuch und für Admins einen Link zur Automation.
- **Schalter in der Liste:** Aus „Aus“ oder „Beobachten“ öffnet ein Tipp die gewohnte Rückfrage für „Aktiv“; aus „Aktiv“
  schaltet ein Tipp sofort aus.
- **Reiter „Akku“:** Mit dem neuen Reiter zeigt er unten nur noch, was gerade passiert, mit „Aus dem Netz laden“ und
  „Laden & Halten“. Dazu kommt oben der Knopf „Steuerung“.
- Ohne die neue Ansicht zeigt `layout: page` in der `akku-steuerung-card` dieselbe Seite als eigene Karte.
- **Korrektur Rückblick:** Lastspitzen und Einspeisen zeigten nie Einträge aus dem Logbuch, weil die Karte sie nicht
  abfragte.
- **Ohne den neuen Reiter bleibt alles wie bisher:** Kompaktansicht, Fenster „Automatiken“ und die neue Ansicht in 64
  bzw. 73 Zuständen mit 1.21.1 verglichen, ohne Unterschied.
- Geprüft auf der Testseite in Safari-Technik (WebKit) und Chrome, am Handy und am PC; die Seite springt beim Aktualisieren
  nicht. Auch mit kleiner Einrichtung (nur „Laden aus Netz“, ohne Bremsen) und als Nicht-Admin. Die Seite läuft an einer echten Anlage (GEN24 10.0 mit HVS); geschaltet wurde dort über die neue Seite noch nichts.
  Die Texte gibt es in allen 12 Sprachen.
- **Beim Aktualisieren:** Nur die Karten, keine neuen Helfer, kein Neustart. Für die neue Seite im Dashboard nach dem
  Reiter „Akku“ ergänzen:
  ```yaml
  - card:
      type: custom:akku-steuerung-neo-card
  ```

## Seite hinter den Akku-Fenstern bleibt stehen · Akku-Zellen 0.24.2 · Paket 1.21.1
- **Fenster der Akku-Karte** (Modul, Verlauf, Akku-Info, BMS-Log, „Modul nachrüsten“, Bilanz): Am Ende eines Fensters scrollt die Seite
  dahinter nicht mehr mit. Für das Fenster „Automatiken“ gilt das schon seit 1.21.0.
- Geprüft mit Safari-Technik (WebKit) und Chrome. In Chrome scrollt die Seite noch mit, wenn der Mauszeiger neben dem Fenster steht.

## Lastspitzen und Einspeisen in der Akku-Steuerung · Akku-Steuerung 0.17.3 · Paket 1.21.0
- **Neu: Lastspitzen** (Blueprint `fronius_akku_lastspitzen.yaml`): Die Karte zeigt die höchste Viertelstunde Netzbezug der letzten
  zwölf Monate. Auf Wunsch bleibt das Laden aus dem Netz unter einer Obergrenze für Haus und Akku zusammen.
- **Neu: Spitzen kappen** (Blueprint `fronius_akku_netzziel.yaml`): Bei fast leerem Akku kommt gleichmäßig wenig Strom aus dem Netz,
  damit der Akku große Verbraucher abfängt. Das lohnt sich nur mit einem Leistungspreis.
- **Neu: Einspeisen** (derselbe Blueprint): speist zu festen Zeiten aus dem Akku ein, bis zu einem eingestellten Ladestand, nur in
  den gewählten Monaten und auf Wunsch nur, wenn am nächsten Tag genug Sonne kommt.
- **Das Fenster „Automatiken“ springt nicht mehr:** In Safari und in der Home-Assistant-App rutschte die Ansicht ganz unten bei jeder
  Aktualisierung nach oben. Und am Ende des Fensters scrollt die Seite dahinter nicht mehr mit.
- Geprüft: 35 Abläufe in der Simulation (`dev/akku-steuerung/test_lastspitzen.py`), deutsch und englisch. Der Netzbezug beim Kappen lief
  15 Minuten an einem GEN24 10.0. **Einspeisen, das Abfangen einer Spitze und das Begrenzen des Netzladens liefen noch an keiner
  echten Anlage** – zuerst auf „Nur beobachten“ stellen.
- **Zeitplan (neu in 1.20.0) getestet:** Er lief 45 Minuten an einem GEN24 10.0, lud den Akku bis zum Ziel, hielt ihn und stellte
  danach alles zurück.
- **Mehrere Türme:** Ein Nutzer meldet, dass eine HVM 27,6 kWh mit 2 Türmen richtig angezeigt wird.
- **Beim Aktualisieren:** Wer die neuen Teile möchte, kopiert `fronius-gen24/akku_steuerung_helfer.yaml` neu (sieben neue Helfer),
  startet Home Assistant neu und importiert die beiden Blueprints.

## Zeitplan und Eigenverbrauch in der Akku-Steuerung · Akku-Steuerung 0.16.0 · PV-Auswertung 0.7.2 · Akku-Zellen 0.24.1 · Paket 1.20.0
- **Neu: Zeitplan** (Blueprint `fronius_akku_zeitplan.yaml`, Abschnitt in der Akku-Steuerungs-Karte). Er startet Laden & Halten
  zu festen Uhrzeiten, z. B. jede Nacht in den günstigen Stunden: laden und halten oder nur halten, mehrere Zeiten, je Wochentag.
  Er schreibt nie selbst in den Wechselrichter und setzt aus, wenn gerade etwas anderes läuft; die Karte nennt den Grund.
- **Neu: Eigenverbrauch** (nur Karte): statt 0 W am Einspeisezähler dauernd 0 bis 200 W Einspeisung halten – für Anlagen mit
  einem zweiten Speicher, der ebenfalls regelt. Braucht fronius_modbus mit Web-Zugang, aber keine Automation.
- Der Rückblick zählt den Zeitplan mit; beide Teile gibt es in allen 12 Sprachen.
- **Korrektur im Beispiel „Laden & Halten nach Uhrzeit“:** Solange nicht bekannt war, wann der Akku zuletzt voll war, konnte das
  Beispiel nach einiger Zeit aussetzen, obwohl kein Vollladen fällig war.
- **PV-Auswertung 0.7.2 und Akku-Zellen 0.24.1:** Die Akku-Ansicht springt am unteren Seitenende nicht mehr alle paar Sekunden,
  auch nicht in Safari und in der Home-Assistant-App am Mac. „Stand vor … s“ bricht nicht mehr abwechselnd um.
- Geprüft: 31 Abläufe des Zeitplans in der Simulation (`dev/akku-steuerung/test_zeitplan.py`), deutsch und englisch; die Karte auf
  der Testseite. Eigenverbrauch mit 20 W an einem GEN24 10.0 getestet. **Der Zeitplan lief noch an keiner echten Anlage** –
  zuerst auf „Nur beobachten“ stellen.
- **Neu in der Fronius-Anleitung:** [Wenn Home Assistant ausfällt](fronius-gen24/README.md#wenn-home-assistant-ausfällt) – mit
  einer Option der Fronius-Integration endet Netzladen eine Stunde nach einem Ausfall von selbst. An einem GEN24 10.0 getestet.
- **Beim Aktualisieren:** Wer den Zeitplan möchte, kopiert `fronius-gen24/akku_steuerung_helfer.yaml` neu (drei neue Helfer),
  startet Home Assistant neu und importiert den Blueprint. „Eigenverbrauch“ erscheint mit `compact: true` von selbst, wenn
  fronius_modbus Web-Zugang hat; `self_consumption: false` blendet es aus.

## Kalibrierhilfe pausiert bei Laden & Halten · Beispiel nach Uhrzeit · Paket 1.19.1
- **Blueprint Kalibrierhilfe:** Hielt Laden & Halten den Akku im Zeitfenster bei höchstens 30 % Ladestand, griff sie auf Stufe
  „Aktiv“ trotzdem ein. Nach 2 Stunden meldete sie einen vollständigen Durchgang und machte 3 Tage Pause, obwohl der Akku gar
  nicht entladen hatte. Dasselbe passierte, wenn das Halten mitten in einem mehr als 2 Stunden alten Eingriff begann.
- Jetzt begrenzt sie während Laden & Halten nicht, löst einen laufenden Eingriff und zählt ihn nicht als Durchgang. Nach
  jedem Ein- und Ausschalten von Laden & Halten wartet sie 5 Minuten: Das Schreiben der Notstromreserve stört Modbus, und am
  Ende entlädt der Akku erst nach rund 3 Minuten wieder.
- Der falsche Durchgang kam auch vor, wenn eine andere Automation die Reserve auf dem Ladestand hielt (z. B. Reserve nachführen
  unter 30 %). Jetzt greift die Kalibrierhilfe nur ein, wenn der Akku gerade entlädt. Steht er vor Ablauf der 2 Stunden
  10 Minuten lang, löst sie und zählt keinen Durchgang.
- **Neue Eingabe „Schalter Laden & Halten“ (optional)**, vorbelegt mit `input_boolean.akku_laden_halten`. An bestehenden
  Automationen ist nichts zu ändern.
- Neu: `dev/akku-steuerung/test_kalibrierhilfe.py` – 15 Abläufe in der Simulation (der Blueprint aus 1.19.0 besteht 6). Die
  Automation selbst lief so noch nicht in Home Assistant.
- **Beim Aktualisieren:** den Blueprint `fronius_akku_kalibrierhilfe.yaml` neu importieren. Karten unverändert, kein Neustart nötig.
- **Neu in der Fronius-Anleitung:** [Beispiel: Laden & Halten nach Uhrzeit](fronius-gen24/README.md#beispiel-laden--halten-nach-uhrzeit) –
  eine Automation zum Einfügen, die den Akku nachts zu einer festen Uhrzeit aus dem Netz lädt, hält und danach das bisherige
  Ziel zurückstellt (für Tarife mit festen günstigen Stunden). In der Simulation mit dem Blueprint getestet, noch nicht an einer
  echten Anlage.

## Alte Daten übernehmen: BYD-Logger und Solar.web · Daten-Import 0.1.0 · Paket 1.19.0
- **Neu:** Karte `daten-import-card`. Sie übernimmt Tageslogs des BYD-Loggers (Zell-Kennzahlen, Sensoren von byd_hvs,
  Tagesarchiv) und Excel-Exporte aus Fronius Solar.web Premium (PV, Netz, Akku, Ladestand) in die Langzeitstatistik.
  Ohne Python und ohne Token, gerechnet wird im Browser.
- Erst Vorschau mit Gegenprobe gegen die eigenen Werte von Home Assistant, dann Sicherung, dann schreiben. Vorhandene Werte
  bleiben, ein zweiter Lauf ändert nichts, jeder Import lässt sich rückgängig machen.
- Zum Übernehmen braucht es Home Assistant 2026.11, für das Tagesarchiv die Begleit-Integration 0.6.0.
- Das Skript `importer/byd_log_import.py` bleibt für ältere Versionen dabei.
- Geprüft: mit echten Daten einer Anlage nachgerechnet; Schreiben, zweiter Lauf, Unterbrechung und Rückweg in einem
  Test-Home-Assistant mit künstlichen Daten.

## Anleitungen: Marketplace statt HACS (03.12.2026, keine neue Version)
- Seit Home Assistant 2026.11 ist HACS eingebaut und heißt **Marketplace**. README und Anleitungen (Deutsch, Englisch)
  beschreiben die Installation jetzt so; der Weg für ältere Versionen mit HACS steht daneben.
- Oben in den READMEs steht jetzt, dass Code und Anleitungen mit KI (Claude) geschrieben wurden.
- An den Karten, Blueprints und der Integration hat sich nichts geändert.

## Fronius-Anleitung und Automationen auf Englisch · Akku-Steuerung 0.15.1 · Paket 1.18.0
- **Neu:** alle 11 Blueprints auch auf Englisch (`blueprints/automation/…_en.yaml`) – Namen, Einstellungen, Meldungen und
  Logbuch-Einträge. Die Logik ist dieselbe wie in den deutschen. Werte, auf die Automationen und Karten prüfen
  („Automatik“, „Nur beobachten“ …), und die Entitäts-IDs bleiben deutsch; die Karte zeigt sie übersetzt.
- **Neu:** [Fronius-Anleitung auf Englisch](fronius-gen24/README.en.md) und die Helfer mit englischen Namen
  (`fronius-gen24/akku_steuerung_helfer_en.yaml` – statt der deutschen Datei, nicht zusätzlich).
- **Akku-Steuerungs-Karte 0.15.1:** Der Rückblick erkennt auch die englischen Logbuch-Einträge.
- **Beim Aktualisieren nichts zu tun:** Deutsche Blueprints, Helfer und bestehende Automationen sind unverändert.
- Geprüft: automatischer Vergleich mit den deutschen Blueprints und die Abläufe von Akku-Steuerung und Laden & Halten in der
  Simulation. Im laufenden Home Assistant sind die englischen Blueprints noch nicht getestet.

## Neue Ansicht mit Umschalter Neu | Klassisch · PV-Auswertung 0.7.0 · Paket 1.17.0
- **Neu:** Statistik, Heatmap, Sonnen-Vorschau und Akku in einer Karte mit Reitern und neuer Oberfläche:
  `type: custom:reiter-neo-card` – eine Zeile genügt, der Rest kommt aus dem Energie-Dashboard und byd_hvs.
- **Umschalter „Neu | Klassisch“** rechts oben: „Klassisch“ zeigt dieselben Daten in den bisherigen Karten. Jedes Gerät
  merkt sich seine Wahl.
- Neue Kartentypen: `reiter-neo-card`, `akku-neo-card`, `pv-statistik-neo-card`, `mppt-heatmap-neo-card`,
  `sonnen-vorschau-neo-card` (dieselben Einstellungen wie die bisherigen Karten). Mit `control:` steht die
  Akku-Steuerung in der Akku-Karte unter den Zellen.
- In allen 12 Sprachen; Zahlen, Datum, Währung und 12-/24-Stunden-Uhr wie in Home Assistant eingestellt.
- **Bestehende Karten und Dashboards bleiben unverändert**; die neue Ansicht erscheint nur, wenn man sie einbaut.

## Laden & Halten wartet auf die Akku-Steuerung · Paket 1.16.2
- **Blueprint Laden & Halten:** Endete das Laden (Ziel erreicht), schrieb Laden & Halten die Notstromreserve in
  derselben Sekunde, in der die Akku-Steuerung den Wechselrichter auf `auto` zurückstellte. Die Reserve geht über den
  Web-Zugang, der Steuermodus über Modbus – beides gleichzeitig stört den Wechselrichter. Am 01.12.2026 um 22:25:51
  (Verlauf: Akku-Modus → Automatik, Notstromreserve 5 → 25 %, Modbus 6 s weg) schlug dadurch das Zurückstellen fehl,
  und der Akku lud bis 100 %; im Test am 02.12. hing es 70 s (Akku 0,5 % über dem Ziel).
- Jetzt wartet Laden & Halten nach jedem Wechsel des Akku-Modus, bis der Steuermodus dazu passt (höchstens 3 Minuten),
  und dann noch 20 s, bevor es die Reserve schreibt – beim Halten nach dem Laden, beim Start aus „Entladen“ und beim
  Ende während des Ladens (Zeit abgelaufen, Schalter aus, „Entladen“ gewählt). Bei erkanntem Stromausfall nicht.
  Der gehaltene Wert ist der Ladestand beim Ende des Ladens (ein kurzes Absinken in der Wartezeit zählt nicht).
  Wurde in der Wartezeit ausgeschaltet oder ist „Halten bis“ abgelaufen, schreibt sie nichts mehr; das übernimmt der
  nächste Lauf.
- **Neue Eingabe „Speicher-Steuermodus“ (empfohlen):** dieselbe Entität von fronius_modbus wie in der Akku-Steuerung.
  Ohne sie wartet die Automation nur die 20 s. Bestehende Automationen laufen unverändert weiter – zum Nachrüsten die
  Automation „Laden & Halten“ öffnen und die Entität eintragen.
- Neu: `dev/akku-steuerung/test_laden_halten.py` – Laden & Halten zusammen mit einer nachgebildeten Akku-Steuerung und
  einem Wechselrichter, bei dem das Schreiben der Reserve Modbus 70 s stört (10 Abläufe; der Blueprint aus 1.16.1
  besteht 4).

## Akku-Steuerung: Meldung auch ohne Verbindung · Paket 1.16.1
- **Fix im Blueprint Akku-Steuerung:** War die Verbindung zum Wechselrichter ganz weg (Integration nicht geladen,
  Ladestand unbekannt), brach die Meldung „… beendet: Höchstdauer abgelaufen“ mit einem Vorlagenfehler ab
  (`round got invalid input 'unknown'`). Das Zurückstellen auf „Automatik“, die Warnung „Achtung … ließ sich nicht
  stellen“ und die Korrektur danach liefen trotzdem; es fehlte nur diese Meldung. Jetzt steht dort „Akku ? %“.
- Testläufe an einem GEN24 10.0 mit HVS (02.12.2026): Laden bis Ziel (40 % genau getroffen, nach 3 s `auto`),
  Höchstdauer (30 min), Leistung im laufenden Laden ändern (≤ 25 s), von Hand beenden (4 s), fronius_modbus 4 Minuten
  deaktiviert (Warnung nach 2½ min, Korrektur bei der nächsten Prüfung), Laden & Halten (laden, halten, Ende zur
  Uhrzeit, vorzeitig aus). Dabei aufgefallen:
  - Nach dem Zurückschreiben der Notstromreserve entlädt der Wechselrichter erst nach ein paar Minuten wieder (im Test
    ~3 min, langsam steigend) – kein Fehler, steht jetzt in der Doku.
  - Das Schreiben der Notstromreserve über den Web-Zugang kann Modbus kurz stören. Am Ende des Ladens bei
    Laden & Halten hing das Zurückstellen auf `auto` dadurch 70 s (der Akku lud 0,5 % weiter); die Wiederholung aus
    1.15.0 fängt das ab.
- `dev/akku-steuerung/test_blueprint.py`: neuer Ablauf „Integration weg beim Ablauf der Höchstdauer“ (13 Abläufe);
  der Vorlagenfehler bricht jetzt wie in Home Assistant den Lauf ab.

## Tag-Leiste im Modul-Fenster · Akku-Zellen 0.24.0 · Paket 1.16.0
- Neu: **Tag-Leiste im Modul-Fenster** über dem Verlauf – „Letzte 24 h“ (live), Heute, Gestern, die Tage davor (Punkt =
  Spreizung laut Tagesarchiv) und 📅 Kalender; bei einem gewählten Tag ‹ ▶ ›. Bisher ging ein früherer Tag nur über die
  Leiste „Tag abspielen“ der Karte (Fenster schließen, Tag wählen, Modul neu öffnen). Dieselbe Wiedergabe wie die Karte:
  Verlauf, Balken, Zellraster und Kennzahlen zeigen den Tag; „Letzte 24 h“ bzw. „Live“ beendet sie.
- Karte außerhalb des Fensters unverändert (Markup live und mit gewähltem Tag gegen 0.23.0 verglichen); am Handy
  bricht die Leiste um.
- 12 Sprachen; Doku DE/EN, READMEs, Bilder 02 und 05.

## Akku-Steuerung prüft den Wechselrichter · Akku-Energie überall vom Wechselrichter · Akku-Zellen 0.23.0 · Akku-Bilanz 0.2.0 · Paket 1.15.0
- **Blueprint Akku-Steuerung mit Prüfung:** Am 01.12.2026 brach beim Zurückstellen auf `auto` die Modbus-Verbindung
  kurz ab („ModbusConnectionError“). Die Automation brach ab, der Akku-Modus stand auf „Automatik“, der
  Wechselrichter lud aber mit `charge_from_grid` bis 100 % weiter (Ziel war 25 %) und gab danach nichts ans Haus ab.
  Jetzt:
  - jeder Schreibbefehl an den Steuermodus wird kontrolliert und bis zu fünfmal wiederholt (über gut 2 Minuten),
  - alle 5 Minuten und nach einem Neustart: passt der Steuermodus zum Akku-Modus? „Automatik“ mit
    `charge_from_grid`/`discharge_to_grid` → zurück auf `auto` (mit den eigenen Aktionen), „Laden aus Netz“/„Entladen“
    mit `auto` → erneut setzen; Steuermodi anderer Automationen (Ladesperre, Lade-Bremse, Kalibrierhilfe) bleiben
    unberührt; verpasste Ziele und Endzeiten werden ebenfalls beendet,
  - Meldungen „Akku-Steuerung korrigiert“ und „Achtung … ließ sich nicht stellen“ (Variable `anlass`: `korrektur`,
    `fehler`), bei längerem Ausfall höchstens alle 30 Minuten, im Logbuch jedes Mal,
  - Netz-Lade-/Entladeleistung mit `continue_on_error`.
- Geprüft mit `dev/akku-steuerung/test_blueprint.py` (12 Abläufe, u. a. der Aussetzer vom 01.12., 8 Minuten Ausfall,
  Entität nicht verfügbar, Start lässt sich nicht setzen, Sperre, verpasstes Ziel, Neustart mit hängendem Modus) und
  mit Testläufen an einem GEN24 10.0 (hängender Modus nach ≤ 5 min korrigiert, Start/Ziel/Rückkehr mit Kontrolle).
- Kacheln **„rein / raus“ und „Wirkungsgrad“** der Akku-Zellen-Karte und die **Lebensdauerwerte im Lebenslauf** der
  Akku-Bilanz kommen jetzt aus den Akku-Zählern der Energie-Einstellungen (beim GEN24 die Zähler des Wechselrichters)
  über die ganze Langzeitstatistik, mit „seit …“. Bisher zeigten beide die Gesamtzähler der BMU. Die BMU misst bei
  kleiner Last zu wenig Strom (siehe 1.13.0) – an einer HVS 12,8 kWh seit 11/2022: BMU 7.358 / 6.011 kWh = 81,7 %,
  Wechselrichter 8.100 / 7.459 kWh = 92,1 %. Tagesarchiv, Akku-Bilanz und Kacheln rechnen damit mit denselben Zählern.
- Die BMU-Werte bleiben sichtbar: in „Akku-Info“ als eigene Zeilen „(BMU)“ (je Turm), in den Kacheln beim Darüberfahren,
  im Lebenslauf als Hinweis.
- Option `totals: bmu` (beide Karten) zeigt die BMU-Zähler wie bisher; `battery: { charge, discharge }` (jetzt auch in
  der Akku-Zellen-Karte) nimmt andere Zähler. Die Akku-Zellen-Karte gibt beides an das Fenster „Bilanz“ weiter.
  Ohne Akku in den Energie-Einstellungen ändert sich nichts. Einträge `entities: { charge_total, discharge_total, eta }`
  bleiben die BMU-Zähler – eine Dashboard-Konfiguration muss nicht angepasst werden.
- Geprüft: mit `totals: bmu`, ohne Akku-Zähler und ohne Verbindung (Akku-Zellen) Markup gleich 0.22.0 bzw. 0.1.1 (alle
  drei Reiter der Bilanz); mit echten Daten zeigen Kacheln, Akku-Info und Lebenslauf dieselben Zahlen.
- 12 Sprachen; Doku DE/EN, READMEs, Bilder 01, 03, 04, 09, 10, 11 und 18.

## Akku-Steuerung 0.15.0 · Paket 1.14.0
- Neu: **Rückblick** oben im Fenster „Automatiken“ (Kompaktansicht). Je Automatik – Vollladen, Reserve nachführen,
  Lade-Bremse, Sanftes Netzladen, Kalibrierhilfe, Entlade-Bremse – aus dem Logbuch der letzten 10 Tage:
  - an wie vielen Tagen sie eingegriffen hat und an wie vielen sie mit „Nur beobachten“ eingegriffen hätte (Tage statt
    Meldungen – die Kalibrierhilfe meldet beim Beobachten stündlich, Reserve nachführen nur jeden 5. Punkt),
  - an wie vielen Tagen es Warnungen gab („ließ sich nicht setzen“, „entlädt trotz angehobener Reserve“), dazu rot im
    Chip „Rückblick“; „anderweitig umgestellt“ der Lade-Bremse zählt nicht (kommt auch beim gewöhnlichen Wechsel auf
    „Laden aus Netz“),
  - Vollladen zusätzlich über seinen Eingriffs-Merker (Start und Ende meldet er nur als Benachrichtigung),
  - die Stufe mit „seit …“ und die letzte Meldung im Wortlaut der Automation (antippen zeigt sie ganz); eine Zeile
    antippen springt zu ihrem Teil.
  So lässt sich vor dem Umstellen auf „Aktiv“ ablesen, wie oft eine Automatik eingegriffen hätte.
- Optionen: `review: { days: 10 }` (Zeitraum; HA hebt das Logbuch so lange auf wie der Recorder, Standard 10 Tage),
  `review: false` (aus), `review: true` (auch ohne `compact`). Ohne `compact` bleibt die Karte wie bisher – Markup und
  Abfragen gegen 0.14.1 verglichen (u. a. die Konfiguration des Energiefluss-Popups).
- Eine Logbuch-Abfrage für Rückblick und „Letzte Eingriffe“; beim Öffnen des Fensters neu (höchstens jede Minute).
- Chips und Rückblick springen nicht mehr unter die feste Kopfzeile des Fensters.
- 12 Sprachen; Doku DE/EN, Fronius-README, Bilder 21 und 22 (neu).

## Akku-Energie vom Wechselrichter · Begleit-Integration 0.5.0 · Tagesarchiv-Skript 1.5.0 · Akku-Zellen 0.22.0 · Paket 1.13.0
- Neu: Das Tagesarchiv kann die **Akku-Energie aus den Energiezählern des Wechselrichters** nehmen statt aus der
  Leistung von byd_hvs. Das BMS kann bei kleiner Last zu wenig Strom melden: An einer HVS 12,8 fehlten nachts
  bis ~0,08 A (auch nach dem BMS-Firmware-Wechsel vom 25.11. kaum anders), übers Jahr ~7 % der Energie; die Energiebilanz des Wechselrichters und das Smart Meter bestätigen die
  Zähler. Betroffen sind geladen/entladen, Kapazitäts-Messungen, „Nutzbare Kapazität“ und kWh je 100 %;
  Zellspannungen, Ladestand und die Leistungskurve bleiben vom BMS.
  - Stundenwerte der beiden Zähler aus der Langzeitstatistik (nur lesend), innerhalb der Stunde nach dem
    Leistungsverlauf des BMS verteilt. Gegen 5-Minuten-Werte aus Solar.web: Tage gleich, Kapazitätsfenster ±0,1 kWh.
  - Alle Tage im Archiv werden einmal neu gerechnet. Die BMS-Werte bleiben im Index (`ein_b`/`eout_b`), `es` sagt die
    Quelle. Ohne Zähler ändert sich nichts (Byte für Byte).
  - Schutz: Stunden mit Lücke oder Ausreißer bleiben beim BMS; zählt ein Zähler zu oft in der Gegenrichtung (falsch,
    vertauscht), bleibt der Tag beim BMS.
- Begleit-Integration 0.5.0: Optionen „Akku geladen – Energiezähler“ und „Akku entladen – Energiezähler“; beim
  Speichern Prüfung gegen das BMS (30 Tage), danach sofort neu rechnen. Sensor „Tagesarchiv“: `energie_quelle`,
  `energie_zaehler`, `tage_energie_zaehler`.
- Tagesarchiv-Skript 1.5.0: `--energy-in`, `--energy-out`, `--energy-check`. Sind die Zähler nicht lesbar
  (umbenannt, entfernt), schreibt der Lauf den Tag trotzdem mit BMS-Energie und meldet das; ältere Tage bleiben.
- Akku-Zellen 0.22.0: „Verlauf & Bericht“ → Kapazität und der Bericht nennen die Quelle der Energie (12 Sprachen).
- Doku DE/EN (Schritt 7), READMEs, Bild 15.

## MPPT-Heatmap 0.7.0 · Paket 1.12.0
- Neu: **kWp-Verlauf je String** (`kwp_until`, z. B. `{ "2025-05-26": 7.2 }` = 7,2 kWp bis einschließlich diesem
  Tag). Wurde eine Anlage erweitert, rechnet „je kWp“ jeden Tag mit der damaligen Größe: Farben, Zahlen,
  kWh/kWp in der Kopfzeile, Vergleich je kWp und die Fehlwert-Grenze (125 % der kWp). Die Kopfzeile zeigt
  „7,20 → 8,61 kWp“, wenn sich die Größe im gezeigten Zeitraum ändert. Geht von Hand (je String) und mit
  `strings: auto` (Liste in der Reihenfolge des Energie-Dashboards oder je Name).
- Ohne `kwp_until` unverändert: 11 Ansichten (Jahr/Monat/Woche, kWh und je kWp, von Hand und `auto`) mit echten
  Daten gegen 0.6.0 verglichen – Markup und Pixel gleich.
- Beschreibung in `docs/pv-karten.md`.

## Akku-Steuerung 0.14.1 · Paket 1.11.1
- Fix: Fenster **„Automatiken“** (Kompaktansicht) am Handy ließ sich nicht schließen – das ✕ lag 12–46 px
  vom oberen Rand, am iPhone also unter Statusleiste bzw. Dynamic Island (HA legt die Seite mit `viewport-fit=cover` darunter). Jetzt rückt die Kopfzeile um
  den Sicherheitsabstand nach unten (wie bei den Fenstern der Akku-Zellen), das Fenster nimmt die sichtbare Höhe
  (`dvh`) statt `vh`, das ✕ ist 44 px groß und bleibt beim Scrollen oben. Breite Bildschirme unverändert.
- Anleitungen DE/EN und Fronius-README ergänzt.

## Akku-Bilanz 0.1.1 · Akku-Zellen 0.21.1 · Akku-Steuerung 0.14.0 · Paket 1.11.0
- Neu: Karte **Akku-Bilanz** (`custom:akku-bilanz-card`) mit drei Reitern, alles aus der Langzeitstatistik der
  Energie-Einstellungen (Stundenwerte von Akku, Netz und Solar) und dem Ladestand:
  - **Bilanz:** je Monat und Jahr eingesparter Netzbezug (Entladung × Bezugspreis) minus entgangene Einspeisung
    (Ladung aus PV × Einspeisetarif) minus Ladung aus dem Netz (× Bezugspreis); Preise je Tag aus den Preis-Sensoren
    (Attribut `tarife` wie bei der PV-Statistik) oder Festpreise. Eine Ladung zählt als Netzladung, wenn die PV sie in
    der Stunde nicht decken konnte. `discharge_factor` für Akku-Zähler auf der Gleichstromseite (~0,95).
  - **Lebenslauf:** geladen, entladen, Vollzyklen und Wirkungsgrad laut BMU (byd_hvs) seit Inbetriebnahme; je Monat
    Zyklen, Energie, Wirkungsgrad (um die Änderung des Ladestands bereinigt), nutzbare Kapazität (Messungen des
    Tagesarchivs), SoH und **Zwangsnachladungen** (Wechselrichter lädt unter seinem Mindest-Ladestand aus dem Netz
    nach, Option `reserve`).
  - **Passt der Akku?** Tage leer / voll / beides je Monat, Ø Tageshub und eine Rechnung mit den Stundenwerten des
    letzten Jahres: wie viel Netzbezug und Geld ein Akku ohne, halb, 1,5- und doppelt so groß gebracht hätte.
  - Mit dem Statistik-Abzug einer echten Anlage (GEN24 + HVS 12,8 kWh) nachgerechnet: Ergebnisse gleich einer
    unabhängigen Rechnung; Zwangsnachladungen aus Stundenwerten 33 gegenüber 30 aus den 2-min-Werten des Archivs.
    Die Ladewege der Karte (Abfragen an HA) sind nur mit der Simulation geprüft.
- Akku-Zellen 0.20.0: **Zwangsnachladungen** als rote Punkte in „Verlauf & Bericht“ (aus der Langzeitstatistik, mit
  Anzahl in der Legende) und als rote Bänder in der Tagesgrafik beim Abspielen eines Tags (aus den 2-min-Werten);
  Option `forced` (`{ reserve: 5 }`, `false` = aus). **BMS-Log: Monatsübersicht** (Umschalter „Liste / Monate“):
  Feinkalibrierungen, Sprünge des Ladestands unten/oben (Anzahl · Ø Punkte), Ausgleich (aus dem Tagesarchiv),
  Fehler, Firmware-Updates und Einschalten je Monat. 12 Sprachen. Hauptansicht unverändert (Markup byte-gleich).
- Akku-Steuerung 0.13.1: **„reicht bis“ beim Entladen genauer** – Verbrauch je Stunde (Median der letzten 14 Tage wie in
  der Sonnen-Vorschau) und die Solarprognose der Energie-Einstellungen statt der jetzigen Leistung; reicht der Akku,
  bis die PV den Verbrauch deckt: „reicht bis zur Sonne (~08:40, noch 12 %)“. Option `night` (`forecast_factor`,
  `false` = wie bisher). kWh je Prozent nur aus Nachtstunden, in denen der Akku den Verbrauch deckt. Ohne Statistik oder
  Prognose unverändert (Markup gleich 0.12.0). Rücktest an echten Nächten
  einer Anlage, mit der gemessenen PV statt der Prognose: „bis zur Sonne“ in 164 von 166 Fällen richtig, Uhrzeit bis
  zur Reserve im Mittel ~1 h zu früh (vorsichtig); mit einer echten Prognose wird es ungenauer.
- **Aufgeräumter Akku-Reiter:** Akku-Zellen 0.21: Knopf **„Bilanz“** oben rechts neben „Akku-Info“ und „BMS-Log“ öffnet die
  Akku-Bilanz in einem Fenster (erscheint, wenn die Karte geladen ist – im Paket immer; `bilanz: false` blendet ihn aus,
  `bilanz: { … }` gibt ihr Optionen mit). Optional Knopf **„Steuerung“** mit `steuerung: { …Optionen der Akku-Steuerung… }`.
  Hauptansicht ohne diese Karten unverändert.
- Akku-Steuerung 0.14.0: **Kompaktansicht** mit `compact: true` – Ladestand, Status („reicht bis …“) und Modus-Knöpfe;
  darunter je Automatik ein Chip mit ihrer Stufe (hervorgehoben bei Eingriff). Ein Chip öffnet das Fenster
  **„Automatiken“** mit allen Teilen an dieser Stelle; die Regler für Leistung, Ziel und Höchstdauer erscheinen erst bei
  „Laden aus Netz“. Ohne `compact` unverändert (Markup gleich 0.13). Akku-Bilanz 0.1.1: `title: false`.
- READMEs DE/EN, Anleitungen DE/EN (Akku-Bilanz, Markierungen, BMS-Monate, Nachtprognose, Kompaktansicht), Bilder 17–21
  neu, 01, 06 und 13–16 aktualisiert.

## Reserve nachführen · Akku-Steuerung 0.12.0 · Paket 1.10.0
- Neu: **Reserve nachführen** (`blueprints/automation/akku_reserve_nachfuehren.yaml`, Idee aus einer Anfrage): für den
  Winter mit wenig PV. Unter dem Startwert (z. B. 40 %) entlädt der Akku nicht mehr; sinkt der Ladestand durch den
  Eigenverbrauch des BMS einen ganzen Punkt unter die Reserve, senkt HA sie auf die nächste ganze Zahl über dem Ladestand
  (1 Punkt je Lauf, nie unter die Untergrenze) – so lädt der Wechselrichter nicht aus dem Netz nach (beobachtet am GEN24:
  gut 2 Punkte unter dem Mindestwert lädt er mit ~415 W bis dorthin). Zurück auf den Startwert, wenn PV den Akku darüber
  lädt. Änderungen erst nach 10 Minuten Bestätigung, angehoben wird nie über den abgerundeten Ladestand. Pause bei Laden &
  Halten (auch solange es seine Reserve noch zurückstellt), Entlade-Bremse, Kalibrierhilfe und „Laden aus
  Netz“/„Entladen“; im Notstrom folgt die Reserve ohne Bestätigungszeit (bis 5 Punkte je Lauf), danach wird einmal neu
  auf dem Ladestand gehalten. Nicht nur für Fronius: braucht nur einen Ladestand-Sensor und die Zahl für Mindest-Ladestand
  bzw. Reserve. In 20 Fällen mit einem Modell des Wechselrichters nachgerechnet; an einer echten Anlage noch nicht
  getestet – welche Einstellung das Nachladen auslöst, vorher prüfen (Test in der Fronius-Anleitung). Neue Helfer
  `input_select.akku_reserve_nachfuhren`, `input_number.akku_reserve_start`, `input_number.akku_reserve_untergrenze`,
  `input_text.akku_reserve_merker`.
- Akku-Steuerung 0.12.0: Teil „Reserve nachführen“ unter „Vollladen“ (Stufe, Startwert, Untergrenze, „hält bei … seit …
  · noch ~N Tage bis …“), erscheint nur, wenn der Helfer existiert; `reserve_follow: false` blendet ihn aus. 12 Sprachen.
  Ohne den Helfer ist die Karte unverändert.
- READMEs DE/EN, Anleitungen DE/EN (Einbau, Abschnitt, Fehlerbehebung), Fronius-Anleitung (Abschnitt, Test) und Bild 07.

## Tagesarchiv in der Begleit-Integration 0.4.0 · Tagesarchiv-Skript 1.4.0 · Akku-Zellen 0.19.1 · Paket 1.9.0
- Neu: Die **Begleit-Integration schreibt das Tagesarchiv selbst** (ab 0.4.0) – kein Skript, keine YAML, kein Neustart.
  Jede Nacht ab 00:20 den Vortag aus der HA-Datenbank (nur lesend, nur SQLite); war HA um die Zeit aus, holt sie es kurz
  nach dem Start nach (fehlende Tage der letzten 9 Tage). Dieselbe Logik wie das Skript: `archiv_core.py` der
  Integration wird aus `archiv/akku_archiv.py` erzeugt und schreibt Byte für Byte dieselben Dateien. Option
  „Tagesarchiv schreiben durch“ (Integration/Skript; ohne Einstellung bleibt es beim Skript, solange es dessen Aktion
  gibt), Knopf „Tagesarchiv jetzt schreiben“, Sensor „Tagesarchiv“ (neuester Tag). Fehler erscheinen wie bisher als
  Meldung „Akku-Tagesarchiv fehlgeschlagen“, die Integration versucht es dann stündlich neu.
- Tagesarchiv-Skript 1.4.0: Lauf als Funktion `run()` (für die Integration), Ergebnis unverändert. Neu ist eine
  Sperrdatei `.akku_archiv.lock` im Archivordner – Skript und Integration schreiben nie gleichzeitig; ein zweiter Lauf
  wird übersprungen (kein Fehler).
- `archiv/akku_archiv_paket.yaml`: Die Automation tut nichts, wenn die Begleit-Integration selbst schreibt (Sensor
  „Tagesarchiv“, Attribut `archiv_quelle: intern`). Umstieg: Option auf „Integration“ stellen, danach Skript und
  YAML entfernen. Eine `akku_archiv.yaml` bis 1.8.0 prüft das noch nicht – beim Umstieg entfernen oder ersetzen.
- Akku-Zellen 0.19.1: Der Hinweis in „Verlauf & Bericht“ ohne Tagesarchiv nennt jetzt die Begleit-Integration ab
  0.4.0 (oder das Skript) – in allen 12 Sprachen.
- Anleitungen DE/EN (Schritt 7, Fehlerbehebung) und READMEs angepasst.

## Akku-Steuerung 0.11.0 · Paket 1.8.0
- Neu: **Sanftes Netzladen** (`fronius_akku_netzladen_sanft.yaml`, Akku-Steuerung 0.11.0 Teil „Sanftes Netzladen“
  unter der Lade-Bremse): senkt bei jeder Ladung aus dem Netz über die Akku-Steuerung (auch Vollladen-Wächter und Laden
  & Halten) die Netz-Ladeleistung des Wechselrichters in zwei Stufen, bevor die höchste Zelle am Ende steil ansteigt –
  Standard ab 3,40 V auf 1.200 W, ab 3,41 V auf 600 W (Stufe 2 vorläufig). Schreibt nur nach unten, merkt sich die
  erreichte Stufe bis zum Ende der Ladung und beendet sie nie selbst. Nachgerechnet: 3,45 V kommen zu spät. Ob es den
  Zellen hilft, ist nicht belegt – das BMS meldet „voll“ bei jeder Leistung bei ≈ 3,65 V. Neue Helfer
  `input_select.akku_netzladen_sanft`, `input_text.akku_netzladen_sanft_merker`.
- Vollladen-Wächter: senkt nicht mehr selbst, wenn Sanftes Netzladen auf „Aktiv“ steht (neues optionales Feld „Stufe
  Sanftes Netzladen“); der Abbruch bleibt. Abbruch jetzt standardmäßig erst ab **3,70 V** (bisher 3,65 V – genau dort
  kalibriert das BMS auf 100 %, ein Abbruch könnte das verhindern). Bestehende Automationen behalten ihren Wert: das Feld
  „Abbruch ab höchster Zelle“ dort auf 3,70 V stellen.
- Fix Entlade-Bremse: Ihren Logbuch-Einträgen fehlte das Pflichtfeld `name` – Home Assistant bricht den Lauf an dieser
  Stelle ab. Die Eingriffe selbst stehen im Ablauf vorher, es fehlten aber alle Einträge – auch die von „Nur
  beobachten“, der Stufe für den Anfang.
- Englische README: Abschnitt zur Entlade-Bremse ergänzt.

## Akku-Zellen 0.19.0 · Akku-Steuerung 0.10.0 · Tagesarchiv-Skript 1.3.0 · Paket 1.7.0
- Neu: **Entlade-Bremse** (`fronius_akku_entlade_bremse.yaml`, Akku-Steuerung 0.10.0 Teil „Entlade-Bremse“): schützt
  eine schwache Zelle am Entladeende – fällt die tiefste Zelle unter die Schwelle (Standard 3,00 V, unter 25 % Ladestand),
  hebt sie die Notstromreserve auf den aktuellen Ladestand an (aufgerundet); Freigabe, sobald der Ladestand wieder
  3 Punkte darüber liegt, bei Stromausfall,
  anderem Akku-Modus oder Stufe. Schreibt die Reserve nie während Laden & Halten und räumt danach selbst auf. Alle 14 Tage
  darf der Akku einmal bis leer laufen (BMS-Kalibrierung unten, Kapazitäts-Messung). Bewusst nicht über
  `block_discharging` (keine Rückfallzeit). Neue Helfer `input_select.akku_entlade_bremse`,
  `input_boolean.akku_entlade_bremse_eingriff`, `input_text.akku_entlade_bremse_merker`.
- „Verlauf & Bericht“: neue Ansicht **Zellen** – für ein Modul (Standard: das schwächste) der Abstand jeder Zelle zum
  Turm-Median beim tiefsten Ladestand, standardmäßig nur an vergleichbaren Tagen (Ladestand bis 10 %); die vier
  schwächsten Zellen farbig, Tabelle mit dem Median der ersten und letzten 7 Tage. Zustandsbericht und Text enthalten
  die schwächsten Zellen des schwächsten Moduls je Turm. Lange Lücken (über 21 Tage) unterbrechen die Linien.
- Tagesarchiv-Skript 1.3.0: je Tag zusätzlich `cd` (Abstand jeder Zelle zum Turm-Median beim tiefsten Ladestand) in
  `index.json`; rechnet alle Tage einmal nach (Stand `ix` 4).

## Akku-Zellen 0.18.0 · Tagesarchiv-Skript 1.2.0 · Paket 1.6.0
- „Verlauf & Bericht“ mit drei Ansichten: **Module** (wie bisher), **Ausgleich** und **Kapazität**.
- **Ausgleich:** je Modul Minuten Balancing je Zelle und Tag (gleitend über 7 Tage), Tabelle mit Ø, Tagen mit
  Ausgleich und Zahl der Zellen; Hinweis, wenn ein Modul kaum ausgeglichen wird, während die anderen viel ausgeglichen
  werden (es steht dann tiefer).
- **Kapazität:** gemessene Energie zwischen leer (tiefste Zelle ≈ 2,85 V, das BMS setzt 1 %) und voll (höchste Zelle
  ≈ 3,65 V, 100 %) – geladen leer → voll und entnommen voll → leer, in kWh und Prozent der Nennkapazität; dazu die Energie
  je 100 % der SOC-Anzeige (Entladung 30–95 %), die Gesundheit laut BMS, der Durchsatz im Zeitraum und aus dem BMS-Log der Sprung des Ladestands an den
  Enden („Start end SOC calibration“).
- **Markierungen** in allen Verlaufsdiagrammen: Firmware-Update, Seriennummer geändert, Fehler (aus dem BMS-Log), Striche
  für leer/voll laut BMS, eigene Markierungen mit der neuen Option `history_marks`.
- Zustandsbericht mit Ausgleich, Kapazität und Markierungen; Tabellen am Handy seitlich scrollbar.
- Tagesarchiv-Skript 1.2.0: je Tag zusätzlich Energie rein/raus, Ausgleich je Modul, Zeitpunkte „leer“/„voll“ und
  daraus die Messungen der nutzbaren Kapazität (`ix`, `ein`/`eout`, `ecv`, `gs`, `kd`/`ks`, `an`, `km`, `bm`/`bn` in
  `index.json`); rechnet ältere Tage aus den Tagesdateien nach. Kurze Lücken bei gleichmäßiger Leistung (z. B. ein
  Neustart) werden überbrückt.
- BMS-Log-Skript: Liste `enden` (alle Sprünge an den Enden, ganzes Log) in der Ereignisliste, `sprung_unten`,
  `sprung_oben` und `sprung_unten_mittel_5` in der Zusammenfassung. Wer den Paketteil bmslog eingebaut hat, ersetzt
  auch `/config/scripts/byd_bmslog.py` – sein stündlicher Sensor schreibt die Ereignisliste sonst ohne `enden`.
- Neu: Blueprint **Frühwarnung** (`byd_akku_fruehwarnung.yaml`): meldet einmal am Tag (höchstens alle 7 Tage), wenn das
  schwächste Modul unter eine Grenze fällt oder sich verschlechtert, der Ladestand unten stark springt oder die nutzbare
  Kapazität unter einen Anteil der Nennkapazität sinkt. Braucht die Begleit-Integration ab 0.3.0
  ([v0.3.0](https://github.com/jdeixi/ha-byd-hvs-hvm-logger-integration/releases/tag/v0.3.0)).
- Anleitung (Deutsch und Englisch) und README mit neuen Abschnitten und Bildern 14 und 15.

## Akku-Zellen 0.17.1 · Akku-Steuerung 0.9.1 · Paket 1.5.0
- BMS-Log: Mit der **Begleit-Integration ab 0.2.0** ([v0.2.0](https://github.com/jdeixi/ha-byd-hvs-hvm-logger-integration/releases/tag/v0.2.0)) **liest sie das Ereignislog selbst** (kein Skript, kein shell_command,
  kein Neustart für den Paketteil nötig). Akku-Zellen 0.17.1 und Akku-Steuerung 0.9.1 finden dafür auch ihren Sensor
  „BMS letzte Kalibrierung“ (statt `sensor.akku_letzte_kalibrierung_bms`); mit dem Skript ändert sich nichts. Doku
  (README, Anleitungen, `bmslog/bmslog_paket.yaml`) entsprechend.
- Neu: **Vollladen-Wächter** (`fronius_akku_vollladen.yaml`, Akku-Steuerung 0.9.0 Abschnitt „Vollladen“): merkt sich,
  wann der Ladestand des BMS zuletzt voll war; ist das länger her als eingestellt (Standard 14 Tage), erinnert er oder
  lädt nachts aus dem Netz auf 100 % – kleine Leistung, Endleistung ab hoher Zelle, Abbruch über 3,65 V, Ende bei
  „voll“ laut BMS, neuer Versuch frühestens nach 3 Tagen; Ziel, Leistung und Dauer der Akku-Steuerung werden zurück-
  gestellt. Neue Helfer `input_select.akku_vollladen`, `input_number.akku_vollladen_tage`,
  `input_datetime.akku_zuletzt_voll`, `input_boolean.akku_vollladen_eingriff`, `input_text.akku_vollladen_merker`.
- Akku-Zellen 0.17.0: „Modul nachrüsten“ nimmt „zuletzt voll“ aus dem Vollladen-Wächter, wenn es ihn gibt.
- Neu: **„Verlauf & Bericht …“** im Fenster „Akku-Info“ (Akku-Zellen 0.17.0): je Tag der Abstand jedes Moduls zum
  Turm-Median beim tiefsten Ladestand (tiefste Zelle bzw. Ø), als Liniendiagramm über 30/90/365 Tage oder alles, mit
  Tabelle Beginn → zuletzt → Änderung – zeigt schwache Module und ob ein neues Modul aufschließt. **Zustandsbericht**
  als HTML-Datei (zum Drucken als PDF für Installateur/BYD) und als Text. Option `history: false`.
- Tagesarchiv-Skript 1.1.0: schreibt dafür je Tag `msoc`, `mt`, `md`, `ml` in `index.json` und rechnet ältere Tage
  nach (höchstens 25 s je Lauf).
- Neu: **„Anfahren und halten“** im Fenster „Modul nachrüsten“ (nur Fronius GEN24, nur Admins): bringt den Akku auf
  den Ziel-Ladestand und hält ihn dort bis zur gewählten Zeit – nach unten über die Notstromreserve (Laden & Halten),
  nach oben über eine **Ladesperre**, damit PV ihn nicht wieder auflädt. Liegt er darüber, entlädt ihn der
  Hausverbrauch; liegt er darunter, lädt Laden & Halten aus dem Netz. Die Karte merkt das bisherige Ziel und setzt
  Ziel, „Halten bis“ und Ladesperre, bevor sie Laden & Halten einschaltet; „Beenden“ stellt alles zurück. Status
  „lädt aus dem Netz“, „✓ Laden gesperrt“ und Warnungen, wenn der Akku trotz Sperre lädt oder die Sperre nach
  3 Minuten nicht greift (Automation fehlt?).
- Neuer Blueprint `fronius_akku_ladesperre.yaml` (eigene Automation, Laden & Halten bleibt unverändert):
  Speicher-Steuermodus `block_charging`, solange Laden & Halten läuft, der Schalter „Akku Halten Ladesperre“ an ist und
  der Akku-Modus „Automatik“ ist; bei jeder Änderung und alle 5 min erneut gesetzt (nach einem Moduswechsel erst nach
  15 s, wenn die Akku-Steuerung fertig ist); am Ende (gleich warum, beim Start mit 1 min Schonfrist) zurück auf
  `auto` (nur wenn noch gesperrt), Ziel-Ladestand zurück; Meldung, wenn der Akku trotz Sperre 5 min lädt.
  **Ungetestet an einer echten Anlage** – Test in der Fronius-Anleitung. Fällt Home Assistant aus, bleibt die Sperre
  stehen (fronius_modbus setzt keine Rückfallzeit).
- Neue Helfer in `fronius-gen24/akku_steuerung_helfer.yaml`: `input_boolean.akku_halten_ladesperre`,
  `input_boolean.akku_ladesperre_eingriff`, `input_number.akku_halten_ziel_vorher`.
- Akku-Steuerung 0.8.0: Laden & Halten zeigt „Laden gesperrt (Modul nachrüsten) · bei Stromausfall gibt der
  Wechselrichter nur das Entladen frei“ bzw. „Ladesperre folgt“.
- Anleitungen (Deutsch/Englisch), README und Fronius-Anleitung ergänzt, Bild „Modul nachrüsten“ neu.
- **README jetzt auf Englisch** (`README.md`, für GitHub und den HACS-Store), die deutsche Fassung steht in
  `README.de.md`; beide verlinken sich oben. Installation in README und Anleitungen: Das Paket steht jetzt im
  HACS-Standard-Store (Suche „BYD HVS/HVM Logger“), das benutzerdefinierte Repository nur noch als Ausweg.
- Englische Bilder der Anleitung mit englischen Dateinamen (`docs/bilder/en/01-overview.png` …).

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
