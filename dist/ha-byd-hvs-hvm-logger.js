// HA BYD HVS/HVM Logger – lädt alle Karten des Pakets (eine Dashboard-Ressource genügt).
// Erzeugt von tools/paket_bauen.py; ?v=… sorgt dafür, dass Browser nach einem Update die neue Fassung laden.
import "./akku-zellen-card.js?v=0.54.3";
import "./akku-steuerung-card.js?v=0.59.0";
import "./akku-bilanz-card.js?v=0.6.2";
import "./pv-statistik-card.js?v=0.8.0";
import "./mppt-heatmap-card.js?v=0.8.4";
import "./sonnen-vorschau-card.js?v=0.4.2";
import "./reiter-card.js?v=0.3.1";
import "./pv-auswertung-neo-card.js?v=0.13.2";
import "./pv-auswertung-neo3-card.js?v=0.5.0";
import "./daten-import-card.js?v=0.4.0";
import "./byd-akku-dashboard-card.js?v=0.4.4";
// Paket-Version und Adresse dieser Datei: Die Karte Akku-Zellen zeigt die Version in „Akku-Info“ und liest diese Datei
// einmal ungecacht nach – steht dort eine neuere Version, läuft im Browser noch eine alte Fassung (Hinweis in der Karte).
globalThis.HA_BYD_LOGGER = { paket: "1.75.0", url: import.meta.url };
