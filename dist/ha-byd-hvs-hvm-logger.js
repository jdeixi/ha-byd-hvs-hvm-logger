// HA BYD HVS/HVM Logger – lädt alle Karten des Pakets (eine Dashboard-Ressource genügt).
// Erzeugt von tools/paket_bauen.py; ?v=… sorgt dafür, dass Browser nach einem Update die neue Fassung laden.
import "./akku-zellen-card.js?v=0.54.4";
import "./akku-steuerung-card.js?v=0.60.0";
import "./akku-bilanz-card.js?v=0.6.3";
import "./pv-statistik-card.js?v=0.8.1";
import "./mppt-heatmap-card.js?v=0.8.5";
import "./sonnen-vorschau-card.js?v=0.4.3";
import "./reiter-card.js?v=0.3.1";
import "./pv-auswertung-neo-card.js?v=0.13.3";
import "./pv-auswertung-neo3-card.js?v=0.5.0";
import "./daten-import-card.js?v=0.4.0";
import "./byd-akku-dashboard-card.js?v=0.4.5";
// Paket-Version und Adresse dieser Datei: Die Karte Akku-Zellen zeigt die Version in „Akku-Info“ und liest diese Datei
// einmal ungecacht nach – steht dort eine neuere Version, läuft im Browser noch eine alte Fassung (Hinweis in der Karte).
globalThis.HA_BYD_LOGGER = { paket: "1.76.0", url: import.meta.url };
