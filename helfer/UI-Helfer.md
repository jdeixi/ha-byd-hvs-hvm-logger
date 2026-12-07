# Template-Sensoren über die Oberfläche anlegen

Alternative zum YAML-Paket `byd_akku_zellen.yaml` (beides zusammen nicht nötig).

**Nur noch ohne die Begleit-Integration nötig:** Ab Version 0.9.0 legt die Begleit-Integration „BYD HVS/HVM Logger“
diese Sensoren selbst an – unter denselben Entitäts-IDs. Wer die Helfer schon hat, kann sie behalten (die
Integration legt nichts doppelt an).

Diese Datei wird aus dem YAML erzeugt – die Templates sind identisch.

Für jeden der vier Sensoren: **Einstellungen → Geräte & Dienste → Helfer → Helfer erstellen → Template → Template-Sensor**

## Akku Zellen-Spreizung

- Name: `Akku Zellen-Spreizung`
- Maßeinheit: `mV` · Geräteklasse: Spannung · Zustandsklasse: Messung
- Danach prüfen: Die Entitäts-ID muss `sensor.akku_zellen_spreizung` lauten (sonst in den Einstellungen der Entität ändern) – Karte, Blueprint und Importer erwarten diesen Namen.
- Gerät (optional): das BYD-Gerät der Integration, dann stehen die Sensoren dort mit

Zustandsvorlage:

```jinja
{%- set p = 'byd' -%}
{%- set T = [states('sensor.' ~ p ~ '_towers') | int(1), 1] | max -%}
{%- set M = states('sensor.' ~ p ~ '_modules') | int(0) -%}
{%- set ns = namespace(v=[]) -%}
{%- for t in range(1, T + 1) -%}{%- for m in range(1, M + 1) -%}
  {%- set ns.v = ns.v + (state_attr('sensor.' ~ p ~ '_tower_' ~ t ~ '_module_' ~ m, 'cell_voltages') or []) | map('int') | list -%}
{%- endfor -%}{%- endfor -%}
{{ ns.v | max - ns.v | min }}
```

Unter **Erweiterte Optionen → Verfügbarkeitsvorlage** (sonst entstehen bei Lesefehlern Ausreißer in der Statistik):

```jinja
{%- set p = 'byd' -%}
{%- set T = [states('sensor.' ~ p ~ '_towers') | int(1), 1] | max -%}
{%- set M = states('sensor.' ~ p ~ '_modules') | int(0) -%}
{%- set C = states('sensor.' ~ p ~ '_modulecellcount') | int(0) -%}
{%- set ns = namespace(n=0) -%}
{%- for t in range(1, T + 1) -%}{%- for m in range(1, M + 1) -%}
  {%- set ns.n = ns.n + (state_attr('sensor.' ~ p ~ '_tower_' ~ t ~ '_module_' ~ m, 'cell_voltages') or []) | count -%}
{%- endfor -%}{%- endfor -%}
{{ ns.n > 0 and ns.n >= T * M * C * 0.9 }}
```

## Akku schwächste Zelle Abweichung

- Name: `Akku schwächste Zelle Abweichung`
- Maßeinheit: `mV` · Geräteklasse: Spannung · Zustandsklasse: Messung
- Danach prüfen: Die Entitäts-ID muss `sensor.akku_schwachste_zelle_abweichung` lauten (sonst in den Einstellungen der Entität ändern) – Karte, Blueprint und Importer erwarten diesen Namen.
- Gerät (optional): das BYD-Gerät der Integration, dann stehen die Sensoren dort mit

Zustandsvorlage:

```jinja
{%- set p = 'byd' -%}
{%- set T = [states('sensor.' ~ p ~ '_towers') | int(1), 1] | max -%}
{%- set M = states('sensor.' ~ p ~ '_modules') | int(0) -%}
{%- set ns = namespace(v=[]) -%}
{%- for t in range(1, T + 1) -%}{%- for m in range(1, M + 1) -%}
  {%- set ns.v = ns.v + (state_attr('sensor.' ~ p ~ '_tower_' ~ t ~ '_module_' ~ m, 'cell_voltages') or []) | map('int') | list -%}
{%- endfor -%}{%- endfor -%}
{%- set s = ns.v | sort -%}
{%- set n = s | count -%}
{%- set med = s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2 -%}
{{ (s[0] - med) | round(0) | int }}
```

Unter **Erweiterte Optionen → Verfügbarkeitsvorlage** (sonst entstehen bei Lesefehlern Ausreißer in der Statistik):

```jinja
{%- set p = 'byd' -%}
{%- set T = [states('sensor.' ~ p ~ '_towers') | int(1), 1] | max -%}
{%- set M = states('sensor.' ~ p ~ '_modules') | int(0) -%}
{%- set C = states('sensor.' ~ p ~ '_modulecellcount') | int(0) -%}
{%- set ns = namespace(n=0) -%}
{%- for t in range(1, T + 1) -%}{%- for m in range(1, M + 1) -%}
  {%- set ns.n = ns.n + (state_attr('sensor.' ~ p ~ '_tower_' ~ t ~ '_module_' ~ m, 'cell_voltages') or []) | count -%}
{%- endfor -%}{%- endfor -%}
{{ ns.n > 0 and ns.n >= T * M * C * 0.9 }}
```

## Akku tiefste Zellspannung

- Name: `Akku tiefste Zellspannung`
- Maßeinheit: `V` · Geräteklasse: Spannung · Zustandsklasse: Messung
- Danach prüfen: Die Entitäts-ID muss `sensor.akku_tiefste_zellspannung` lauten (sonst in den Einstellungen der Entität ändern) – Karte, Blueprint und Importer erwarten diesen Namen.
- Gerät (optional): das BYD-Gerät der Integration, dann stehen die Sensoren dort mit

Zustandsvorlage:

```jinja
{%- set p = 'byd' -%}
{%- set T = [states('sensor.' ~ p ~ '_towers') | int(1), 1] | max -%}
{%- set M = states('sensor.' ~ p ~ '_modules') | int(0) -%}
{%- set ns = namespace(v=[]) -%}
{%- for t in range(1, T + 1) -%}{%- for m in range(1, M + 1) -%}
  {%- set ns.v = ns.v + (state_attr('sensor.' ~ p ~ '_tower_' ~ t ~ '_module_' ~ m, 'cell_voltages') or []) | map('int') | list -%}
{%- endfor -%}{%- endfor -%}
{{ (ns.v | min / 1000) | round(3) }}
```

Unter **Erweiterte Optionen → Verfügbarkeitsvorlage** (sonst entstehen bei Lesefehlern Ausreißer in der Statistik):

```jinja
{%- set p = 'byd' -%}
{%- set T = [states('sensor.' ~ p ~ '_towers') | int(1), 1] | max -%}
{%- set M = states('sensor.' ~ p ~ '_modules') | int(0) -%}
{%- set C = states('sensor.' ~ p ~ '_modulecellcount') | int(0) -%}
{%- set ns = namespace(n=0) -%}
{%- for t in range(1, T + 1) -%}{%- for m in range(1, M + 1) -%}
  {%- set ns.n = ns.n + (state_attr('sensor.' ~ p ~ '_tower_' ~ t ~ '_module_' ~ m, 'cell_voltages') or []) | count -%}
{%- endfor -%}{%- endfor -%}
{{ ns.n > 0 and ns.n >= T * M * C * 0.9 }}
```

## Akku höchste Zellspannung

- Name: `Akku höchste Zellspannung`
- Maßeinheit: `V` · Geräteklasse: Spannung · Zustandsklasse: Messung
- Danach prüfen: Die Entitäts-ID muss `sensor.akku_hochste_zellspannung` lauten (sonst in den Einstellungen der Entität ändern) – Karte, Blueprint und Importer erwarten diesen Namen.
- Gerät (optional): das BYD-Gerät der Integration, dann stehen die Sensoren dort mit

Zustandsvorlage:

```jinja
{%- set p = 'byd' -%}
{%- set T = [states('sensor.' ~ p ~ '_towers') | int(1), 1] | max -%}
{%- set M = states('sensor.' ~ p ~ '_modules') | int(0) -%}
{%- set ns = namespace(v=[]) -%}
{%- for t in range(1, T + 1) -%}{%- for m in range(1, M + 1) -%}
  {%- set ns.v = ns.v + (state_attr('sensor.' ~ p ~ '_tower_' ~ t ~ '_module_' ~ m, 'cell_voltages') or []) | map('int') | list -%}
{%- endfor -%}{%- endfor -%}
{{ (ns.v | max / 1000) | round(3) }}
```

Unter **Erweiterte Optionen → Verfügbarkeitsvorlage** (sonst entstehen bei Lesefehlern Ausreißer in der Statistik):

```jinja
{%- set p = 'byd' -%}
{%- set T = [states('sensor.' ~ p ~ '_towers') | int(1), 1] | max -%}
{%- set M = states('sensor.' ~ p ~ '_modules') | int(0) -%}
{%- set C = states('sensor.' ~ p ~ '_modulecellcount') | int(0) -%}
{%- set ns = namespace(n=0) -%}
{%- for t in range(1, T + 1) -%}{%- for m in range(1, M + 1) -%}
  {%- set ns.n = ns.n + (state_attr('sensor.' ~ p ~ '_tower_' ~ t ~ '_module_' ~ m, 'cell_voltages') or []) | count -%}
{%- endfor -%}{%- endfor -%}
{{ ns.n > 0 and ns.n >= T * M * C * 0.9 }}
```
