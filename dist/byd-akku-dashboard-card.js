/* BYD Akku – Dashboard zum Auswählen (HA BYD HVS/HVM Logger, ab Paket 1.31.0)
 *
 * Keine Karte, sondern eine „Dashboard-Strategie“: Home Assistant fragt sie beim Öffnen des Dashboards, was zu zeigen
 * ist. Sie schreibt nichts und speichert nichts – das Dashboard entsteht jedes Mal neu aus dem, was es gerade gibt.
 *
 * Einrichten:  Einstellungen → Dashboards → Dashboard hinzufügen → „BYD Akku“ (unter „Community-Dashboards“).
 * Oder von Hand: neues leeres Dashboard → ⋮ → Raw-Konfigurationseditor:
 *     strategy:
 *       type: custom:byd-akku
 *
 * Inhalt: eine Ansicht mit „Alles in einer Ansicht“ (reiter-neo-card) – genau mit dem, was „Karte hinzufügen“ dort
 * einträgt: Akku-Steuerung und Reiter „Steuerung“, wenn es die Helfer gibt; der Trend, wenn es den Kennzahl-Sensor gibt.
 * Ab 0.3.0 gibt es den Reiter „Steuerung“ auch ohne die Helfer, sobald es den Speicher-Steuermodus des Wechselrichters
 * gibt: Er zeigt dann, welche Helfer fehlen, und Admins legen sie dort an.
 *
 * Optionen (alle freiwillig):
 *     title: Mein Akku            # Titel des Dashboards
 *     akku:                       # (ab 0.2.0) eigene Einstellungen nur für die Akku-Karte – kommen zu den automatisch
 *       soc_decimals: 1           #   gefundenen dazu, das Dashboard richtet sich weiter selbst ein. Alles, was
 *       soc_entity: sensor.…      #   akku-neo-card kennt; `control:` wird Schlüssel für Schlüssel ergänzt, z. B.
 *       control:                  #   wenn ein Helfer der Akku-Steuerung bei dir anders heißt:
 *         power_entity: input_number.meine_ladeleistung
 *     card:                       # eigene Einstellungen für die Karte – ersetzen die automatisch gefundenen
 *       default: statistik        #   z. B. auf „Statistik“ öffnen statt auf „Akku“
 *       tabs: […]                 #   oder die Reiter selbst festlegen (wie bei reiter-neo-card)
 *     steuerung: false            # (ab 0.3.0) ohne Reiter „Steuerung“ und ohne Bedienung in der Akku-Karte
 *
 * Ab 0.3.1 (ab HA 2026.7): neu gebaut wird nur, wenn sich wirklich etwas ändert, und nie, solange in der
 * Akku-Steuerung „Helfer anlegen“ oder „Einrichtung“ offen ist oder „Blueprints aktualisieren“ läuft.
 */
const BYD_DASHBOARD_VERSION = "0.3.1";
const BYD_DASHBOARD_TYPE = "byd-akku";
const BYD_DASHBOARD_CARD = "reiter-neo-card";

// I18N-START (von tools/i18n_merge.py erzeugt – Texte nur in byd-akku-dashboard.i18n.json ändern)
const BYD_DASHBOARD_I18N = {
  "de":{"name":"BYD Akku","description":"Akku, PV-Auswertung und Steuerung in einer Ansicht – ohne YAML.","view":"Akku","missing_title":"Karten des Pakets fehlen","missing_text":"Die Karten des Pakets „HA BYD HVS/HVM Logger“ sind nicht geladen. Trage unter Einstellungen → Dashboards → ⋮ → Ressourcen die Datei `ha-byd-hvs-hvm-logger.js` ein (HACS macht das von selbst) und lade die Seite neu."},
  "en":{"name":"BYD battery","description":"Battery, PV analysis and control in one view – no YAML.","view":"Battery","missing_title":"The package's cards are missing","missing_text":"The cards of the package “HA BYD HVS/HVM Logger” are not loaded. Add the file `ha-byd-hvs-hvm-logger.js` under Settings → Dashboards → ⋮ → Resources (HACS does this for you) and reload the page."},
  "it":{"name":"Batteria BYD","description":"Batteria, analisi FV e controllo in un'unica vista – senza YAML.","view":"Batteria","missing_title":"Mancano le schede del pacchetto","missing_text":"Le schede del pacchetto «HA BYD HVS/HVM Logger» non sono caricate. Aggiungi il file `ha-byd-hvs-hvm-logger.js` in Impostazioni → Plance → ⋮ → Risorse (HACS lo fa da solo) e ricarica la pagina."},
  "fr":{"name":"Batterie BYD","description":"Batterie, analyse PV et commande dans une seule vue – sans YAML.","view":"Batterie","missing_title":"Les cartes du paquet manquent","missing_text":"Les cartes du paquet « HA BYD HVS/HVM Logger » ne sont pas chargées. Ajoutez le fichier `ha-byd-hvs-hvm-logger.js` sous Paramètres → Tableaux de bord → ⋮ → Ressources (HACS le fait tout seul) et rechargez la page."},
  "es":{"name":"Batería BYD","description":"Batería, análisis FV y control en una sola vista, sin YAML.","view":"Batería","missing_title":"Faltan las tarjetas del paquete","missing_text":"Las tarjetas del paquete «HA BYD HVS/HVM Logger» no están cargadas. Añade el archivo `ha-byd-hvs-hvm-logger.js` en Ajustes → Paneles de control → ⋮ → Recursos (HACS lo hace por ti) y recarga la página."},
  "pt":{"name":"Bateria BYD","description":"Bateria, análise FV e controlo numa só vista – sem YAML.","view":"Bateria","missing_title":"Faltam os cartões do pacote","missing_text":"Os cartões do pacote «HA BYD HVS/HVM Logger» não estão carregados. Adiciona o ficheiro `ha-byd-hvs-hvm-logger.js` em Definições → Painéis → ⋮ → Recursos (o HACS faz isto por ti) e recarrega a página."},
  "cs":{"name":"Baterie BYD","description":"Baterie, vyhodnocení FV a řízení v jednom zobrazení – bez YAML.","view":"Baterie","missing_title":"Chybí karty balíčku","missing_text":"Karty balíčku „HA BYD HVS/HVM Logger“ nejsou načtené. Přidej soubor `ha-byd-hvs-hvm-logger.js` v Nastavení → Ovládací panely → ⋮ → Zdroje (HACS to udělá sám) a načti stránku znovu."},
  "pl":{"name":"Bateria BYD","description":"Bateria, analiza PV i sterowanie w jednym widoku – bez YAML.","view":"Bateria","missing_title":"Brakuje kart pakietu","missing_text":"Karty pakietu „HA BYD HVS/HVM Logger” nie są załadowane. Dodaj plik `ha-byd-hvs-hvm-logger.js` w Ustawienia → Dashboardy → ⋮ → Zasoby (HACS robi to sam) i odśwież stronę."},
  "sl":{"name":"Baterija BYD","description":"Baterija, analiza FV in krmiljenje v enem pogledu – brez YAML.","view":"Baterija","missing_title":"Manjkajo kartice paketa","missing_text":"Kartice paketa »HA BYD HVS/HVM Logger« niso naložene. Dodaj datoteko `ha-byd-hvs-hvm-logger.js` pod Nastavitve → Nadzorne plošče → ⋮ → Viri (HACS to naredi sam) in znova naloži stran."},
  "hr":{"name":"Baterija BYD","description":"Baterija, analiza FN i upravljanje u jednom prikazu – bez YAML-a.","view":"Baterija","missing_title":"Nedostaju kartice paketa","missing_text":"Kartice paketa „HA BYD HVS/HVM Logger” nisu učitane. Dodaj datoteku `ha-byd-hvs-hvm-logger.js` pod Postavke → Nadzorne ploče → ⋮ → Resursi (HACS to radi sam) i ponovno učitaj stranicu."},
  "sk":{"name":"Batéria BYD","description":"Batéria, vyhodnotenie FV a riadenie v jednom zobrazení – bez YAML.","view":"Batéria","missing_title":"Chýbajú karty balíka","missing_text":"Karty balíka „HA BYD HVS/HVM Logger“ nie sú načítané. Pridaj súbor `ha-byd-hvs-hvm-logger.js` v Nastavenia → Ovládacie panely → ⋮ → Zdroje (HACS to urobí sám) a načítaj stránku znova."},
  "nl":{"name":"BYD-batterij","description":"Batterij, PV-analyse en bediening in één weergave – zonder YAML.","view":"Batterij","missing_title":"De kaarten van het pakket ontbreken","missing_text":"De kaarten van het pakket “HA BYD HVS/HVM Logger” zijn niet geladen. Voeg het bestand `ha-byd-hvs-hvm-logger.js` toe onder Instellingen → Dashboards → ⋮ → Bronnen (HACS doet dit vanzelf) en laad de pagina opnieuw."}
};
// I18N-END

const bydDashLang = (hass) => {
  let l = (hass && (hass.locale && hass.locale.language || hass.language)) || "";
  if (!l) { try { l = JSON.parse(localStorage.getItem("selectedLanguage") || '""') || ""; } catch (e) { l = ""; } }
  l = String(l || navigator.language || "en").toLowerCase().split("-")[0];
  return BYD_DASHBOARD_I18N[l] ? l : "en";
};
const bydDashText = (hass, key) => (BYD_DASHBOARD_I18N[bydDashLang(hass)] || {})[key] || BYD_DASHBOARD_I18N.de[key] || key;
// Auf die Karten warten: Die Lade-Datei des Pakets holt sie vor dieser Datei; einzeln eingetragene Ressourcen können später
// kommen – und die Neo-Karten entstehen erst, wenn es ihre Vorgänger gibt. Ohne das Warten fehlten beim ersten Öffnen
// Steuerung und Trend. Höchstens einmal 3 s (fehlt eine Karte ganz, wartet das Dashboard beim nächsten Mal nicht wieder).
const BYD_DASHBOARD_WARTEN = [BYD_DASHBOARD_CARD, "akku-neo-card", "akku-steuerung-card", "akku-steuerung-neo-card"];
let bydDashGewartet = false;
const bydDashCard = async (ms = 3000) => {
  if (!bydDashGewartet && BYD_DASHBOARD_WARTEN.some((n) => !customElements.get(n))) {
    await Promise.race([Promise.all(BYD_DASHBOARD_WARTEN.map((n) => customElements.whenDefined(n))), new Promise((ok) => setTimeout(ok, ms))]);
    bydDashGewartet = true;
  }
  return customElements.get(BYD_DASHBOARD_CARD) || null;
};

const BYD_DASHBOARD_AKKU = "custom:akku-neo-card", BYD_DASHBOARD_STEUERUNG = "custom:akku-steuerung-neo-card";
// ohne eigene Reiter zeigt reiter-neo-card diese vier – für `akku:` müssen sie ausgeschrieben werden
const BYD_DASHBOARD_REITER = ["custom:pv-statistik-neo-card", "custom:mppt-heatmap-neo-card", "custom:sonnen-vorschau-neo-card", BYD_DASHBOARD_AKKU];
const bydDashObj = (o) => (o && typeof o === "object" && !Array.isArray(o) ? o : null);
/* `akku:` (0.2.0): eigene Einstellungen nur für die Akku-Karte, zusätzlich zu den automatisch gefundenen. `control`
 * wird Schlüssel für Schlüssel ergänzt (ein anders benannter Helfer genügt). Bringt erst `akku.control` die Steuerung
 * mit (das Paket hat keine Helfer gefunden), kommt auch der Reiter „Steuerung“ dazu – aber nur, solange die Reiter
 * nicht selbst festgelegt sind (`card.tabs`): wer sie festlegt, bestimmt sie allein. */
const bydDashAkku = (card, akku, eigeneReiter, vorgabe = {}) => {
  if (!akku || !Object.keys(akku).length) return card;
  let tabs = Array.isArray(card.tabs) && card.tabs.length ? card.tabs : BYD_DASHBOARD_REITER.map((type) => ({ card: { type } }));
  // (0.3.0) Ohne Helfer bringt das Paket den Reiter „Steuerung“ mit eigenen Einträgen, wenn es den Speicher-Steuermodus
  // gibt. Kommt die Steuerung über `akku.control`, sind diese Einträge die Grundlage, `akku.control` geht vor – und der
  // Reiter nimmt sie dann vom Akku (wie mit Helfern). Sonst stünden im Reiter weiter die Namen des Pakets. Ohne diesen
  // Reiter ist die Grundlage „Karte hinzufügen“ der Akku-Steuerung (`vorgabe`) – ein einzelner Helfer in `akku.control`
  // ergab vorher einen Konfigurationsfehler („mode_entity fehlt“).
  const st = !eigeneReiter && tabs.find((t) => t && t.card && t.card.type === BYD_DASHBOARD_STEUERUNG && t.card.mode_entity);
  const { type: _t, layout: _l, ...basis } = (st && st.card) || vorgabe;
  let neueSteuerung = false;
  tabs = tabs.map((t) => {
    const k = t && t.card; if (!k || k.type !== BYD_DASHBOARD_AKKU) return t;
    const neu = { ...k, ...akku, type: BYD_DASHBOARD_AKKU };
    if (bydDashObj(akku.control) && bydDashObj(k.control)) neu.control = { ...k.control, ...akku.control };
    else if (bydDashObj(akku.control)) neu.control = { ...basis, ...akku.control };
    neueSteuerung = neueSteuerung || (!bydDashObj(k.control) && !!bydDashObj(neu.control));
    return { ...t, card: neu };
  });
  if (neueSteuerung && !eigeneReiter) {
    tabs = st ? tabs.map((t) => (t === st ? { ...t, card: { type: BYD_DASHBOARD_STEUERUNG } } : t))
      : tabs.some((t) => t && t.card && t.card.type === BYD_DASHBOARD_STEUERUNG) ? tabs : [...tabs, { card: { type: BYD_DASHBOARD_STEUERUNG } }];
  }
  return { ...card, tabs };
};
/* `steuerung: false` (0.3.0): ohne Akku-Steuerung – kein Reiter „Steuerung“, der Akku ohne `control` und ohne Hinweis
 * darauf. Gilt nicht, wenn die Reiter selbst festgelegt sind (`card.tabs`). */
const bydDashOhneSteuerung = (card) => {
  const tabs = Array.isArray(card.tabs) && card.tabs.length ? card.tabs : BYD_DASHBOARD_REITER.map((type) => ({ card: { type } }));
  return { ...card, tabs: tabs.filter((t) => !(t && t.card && t.card.type === BYD_DASHBOARD_STEUERUNG)).map((t) => {
    const k = t && t.card; return k && k.type === BYD_DASHBOARD_AKKU ? { ...t, card: { ...k, control: false } } : t;
  }) };
};

/* Das Dashboard aus den Einstellungen und dem, was es gerade gibt – ohne Warten, damit es auch shouldRegenerate (B-062)
 * rechnen kann. K = reiter-neo-card oder null (Karten des Pakets fehlen). */
const bydDashBauen = (config, hass, K) => {
  const c = config || {}, title = c.title || bydDashText(hass, "name");
  const view = { title: bydDashText(hass, "view"), path: "akku", icon: "mdi:home-battery", type: "panel" };
  if (!K) return { title, views: [{ ...view, cards: [{ type: "markdown", title: bydDashText(hass, "missing_title"), content: bydDashText(hass, "missing_text") }] }] };
  let stub = {};
  try { stub = (K.getStubConfig && K.getStubConfig(hass)) || {}; } catch (e) { stub = {}; }
  const eigen = c.card && typeof c.card === "object" && !Array.isArray(c.card) ? c.card : {}, eigeneReiter = Array.isArray(eigen.tabs) && eigen.tabs.length > 0;
  // Das Dashboard heißt „BYD Akku“ – es öffnet auf dem Reiter „Akku“ (mit card: { default: statistik } änderbar)
  let vorgabe = {}; // was „Karte hinzufügen“ der Akku-Steuerung einträgt, ohne compact (setzt der Akku selbst)
  try { const S = customElements.get("akku-steuerung-card"), { compact, type, ...v } = (S && S.getStubConfig && S.getStubConfig(hass)) || {}; vorgabe = v; } catch (e) { vorgabe = {}; }
  let karte = bydDashAkku({ default: "akku", ...stub, ...eigen }, bydDashObj(c.akku), eigeneReiter, vorgabe);
  if (c.steuerung === false && !eigeneReiter) karte = bydDashOhneSteuerung(karte);
  return { title, views: [{ ...view, cards: [{ ...karte, type: "custom:" + BYD_DASHBOARD_CARD }] }] };
};

/* B-062 (0.3.1): Ab HA 2026.7 baut Home Assistant ein Strategie-Dashboard bei jeder Änderung der Register neu (jeder
 * angelegte Helfer ist eine) – und ersetzt dabei alle Karten. Lief gerade „Helfer anlegen“ oder „Einrichtung“,
 * verschwand das Fenster. Seit derselben Version fragt HA vorher hier nach: neu bauen nur, wenn das Dashboard danach
 * anders aussähe, und nie, solange ein Fenster „Helfer anlegen“ oder „Einrichtung“ offen ist oder „Blueprints
 * aktualisieren“ läuft (dann gleich danach). HA 2026.4 bis 2026.6 baut ohne Nachfrage neu, sobald sich das Dashboard
 * ändert (davor nur ein Hinweis „neu laden?“). Wird
 * die Karte doch ersetzt, übernimmt die neue Akku-Steuerung das offene Fenster der alten (akku-steuerung-card ab 0.33.0). */
const bydDashLetzt = new Map(); // Einstellungen (JSON) → zuletzt gebautes Dashboard (JSON)
let bydDashPruefenBis = 0, bydDashNachholen = false;
// wie Home Assistant: alte Form { type, options: {…} } → { type, … }
const bydDashNorm = (c) => {
  const o = c || {}, k = Object.keys(o);
  return k.length === 2 && bydDashObj(o.options) && "type" in o ? { type: o.type, ...o.options } : o;
};
const bydDashKey = (c) => { try { return JSON.stringify(bydDashNorm(c)); } catch (e) { return ""; } };
const bydDashHalt = () => { try { return !!(window.__haBydAkkuHalt && window.__haBydAkkuHalt()); } catch (e) { return false; } };

class BydAkkuDashboardStrategy extends HTMLElement {
  static async generate(config, hass) {
    const K = await bydDashCard(), out = bydDashBauen(config, hass, K);
    try { bydDashLetzt.set(bydDashKey(config), JSON.stringify(out)); } catch (e) { /* egal */ }
    return out;
  }
  // HA ruft das bei jeder Änderung von hass auf (auch jedem Zustand) – deshalb erst rechnen, wenn sich das Register der
  // Entitäten geändert hat (dann 5 s lang: der Zustand eines neuen Helfers kommt oft erst kurz danach) oder etwas
  // nachzuholen ist.
  static shouldRegenerate(config, oldHass, newHass) {
    if (!oldHass || !newHass) return false;
    if (oldHass.entities !== newHass.entities) bydDashPruefenBis = Date.now() + 5000;
    if (!bydDashNachholen && Date.now() > bydDashPruefenBis) return false;
    if (bydDashHalt()) { bydDashNachholen = true; return false; }
    bydDashNachholen = false;
    const key = bydDashKey(config);
    let neu;
    try { neu = JSON.stringify(bydDashBauen(config, newHass, customElements.get(BYD_DASHBOARD_CARD) || null)); } catch (e) { return false; }
    if (neu === bydDashLetzt.get(key)) return false;
    bydDashLetzt.set(key, neu); // schon jetzt merken: Scheitert das Bauen bei HA, nicht bei jeder Änderung wieder
    return true;
  }
}
if (!customElements.get("ll-strategy-dashboard-" + BYD_DASHBOARD_TYPE)) {
  customElements.define("ll-strategy-dashboard-" + BYD_DASHBOARD_TYPE, BydAkkuDashboardStrategy);
  // Auswahl „Dashboard hinzufügen“ (neuere HA-Versionen; ältere überlesen den Eintrag)
  window.customStrategies = window.customStrategies || [];
  window.customStrategies.push({ type: BYD_DASHBOARD_TYPE, strategyType: "dashboard", name: bydDashText(null, "name"), description: bydDashText(null, "description"),
    documentationURL: "https://github.com/jdeixi/ha-byd-hvs-hvm-logger#readme" });
  console.info(`%c BYD-AKKU-DASHBOARD %c ${BYD_DASHBOARD_VERSION} `, "background:#1b5e20;color:#fff;border-radius:3px 0 0 3px", "background:#333;color:#fff;border-radius:0 3px 3px 0");
}
