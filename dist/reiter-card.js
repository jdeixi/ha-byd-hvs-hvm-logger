/*
 * Reiter-Karte für Home Assistant: mehrere Karten in einer, oben Reiter zum Umschalten.
 * - Die gewählte Karte wird erst beim ersten Öffnen ihres Reiters erzeugt und danach behalten.
 * - Die Auswahl wird je Gerät gemerkt (localStorage), nicht über einen gemeinsamen Helfer.
 * - Direkt-Link: …/seite#heatmap öffnet den Reiter mit id „heatmap“.
 * Keine Abhängigkeiten, eine Datei.
 *
 * type: custom:reiter-card
 * key: pv-auswertung            # Name, unter dem die Auswahl gemerkt wird
 * back: { name: Energiefluss, path: /lovelace/pv-anlage }   # optional, nur ohne HA-Kopfzeile sichtbar (back_show: always/never)
 * tabs:
 *   - { name: Statistik, id: statistik, card: { type: custom:pv-statistik-card, … } }
 */
const RC_VERSION = "0.2.1";

class ReiterCard extends HTMLElement {
  static getStubConfig() { return { tabs: [{ name: "Reiter 1", card: { type: "markdown", content: "Inhalt" } }] }; }

  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._cards = new Map(); // Index -> Karten-Element
    this._onHash = () => this._fromHash(true);
  }

  setConfig(config) {
    if (!config || !Array.isArray(config.tabs) || !config.tabs.length) throw new Error("tabs: mit mindestens einem Reiter angeben");
    this._config = { ...config, tabs: config.tabs.map((t, i) => ({ ...t, id: String(t.id || `reiter${i + 1}`) })) };
    this._cards.clear();
    this._sel = this._initial();
    this._build();
  }

  set hass(hass) {
    this._hass = hass;
    this._applyBack();
    const el = this._cards.get(this._sel);
    if (el) el.hass = hass; // nur die sichtbare Karte bekommt laufend neue Werte
    else this._show(this._sel);
  }

  getCardSize() { const el = this._cards.get(this._sel); return 1 + (el && el.getCardSize ? Number(el.getCardSize()) || 6 : 6); }
  getGridOptions() { return { columns: "full", rows: "auto" }; }

  // HA navigiert per pushState (kein hashchange): auch auf „location-changed“ hören und beim Wiedereinhängen prüfen
  connectedCallback() { window.addEventListener("hashchange", this._onHash); window.addEventListener("location-changed", this._onHash); this._fromHash(true); }
  disconnectedCallback() { window.removeEventListener("hashchange", this._onHash); window.removeEventListener("location-changed", this._onHash); }

  /* ---------- Auswahl ---------- */
  _storeKey() { return "reiter-card:" + (this._config.key || this._config.tabs.map((t) => t.id).join("|")); }
  _initial() {
    const tabs = this._config.tabs;
    const h = (location.hash || "").slice(1);
    const byHash = tabs.findIndex((t) => t.id === h);
    if (byHash >= 0) return byHash;
    try { const saved = localStorage.getItem(this._storeKey()); const i = tabs.findIndex((t) => t.id === saved); if (i >= 0) return i; } catch (e) { /* privates Fenster */ }
    const d = tabs.findIndex((t) => t.id === this._config.default);
    return d >= 0 ? d : 0;
  }
  _fromHash(render) {
    if (!this._config) return;
    const i = this._config.tabs.findIndex((t) => t.id === (location.hash || "").slice(1));
    if (i >= 0 && i !== this._sel) { this._sel = i; if (render) this._update(); }
  }
  _choose(i) {
    if (i === this._sel) return;
    this._sel = i;
    try { localStorage.setItem(this._storeKey(), this._config.tabs[i].id); } catch (e) { /* egal */ }
    // Direkt-Link im Adressfeld mitführen, ohne einen neuen Verlaufseintrag anzulegen
    try { history.replaceState(history.state, "", `${location.pathname}${location.search}#${this._config.tabs[i].id}`); } catch (e) { /* egal */ }
    this._update();
  }

  /* ---------- Aufbau ---------- */
  _build() {
    const c = this._config;
    this.shadowRoot.innerHTML = `<style>${RC_CSS}</style><div class="row"><button class="back" hidden></button><div class="bar" role="tablist"></div></div><div class="body"></div>`;
    const bar = this.shadowRoot.querySelector(".bar");
    if (c.back && c.back.path) {
      const b = this.shadowRoot.querySelector(".back");
      b.textContent = `‹ ${c.back.name || "Zurück"}`;
      b.addEventListener("click", () => {
        history.pushState(null, "", c.back.path);
        window.dispatchEvent(new CustomEvent("location-changed", { detail: { replace: false }, bubbles: true, composed: true }));
      });
    }
    c.tabs.forEach((t, i) => {
      const b = document.createElement("button");
      b.setAttribute("role", "tab");
      b.dataset.i = i;
      b.innerHTML = (t.icon ? `<ha-icon icon="${t.icon}"></ha-icon>` : "") + `<span></span>`;
      b.querySelector("span").textContent = t.name || t.id;
      b.addEventListener("click", () => this._choose(i));
      bar.appendChild(b);
    });
    // Pfeiltasten wechseln den Reiter (Tastatur)
    bar.addEventListener("keydown", (e) => {
      if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
      const n = c.tabs.length, i = (this._sel + (e.key === "ArrowRight" ? 1 : n - 1)) % n;
      this._choose(i); bar.children[i].focus();
    });
    this._update();
  }

  // Zurück-Knopf nur ohne HA-Kopfzeile (Karte beginnt ganz oben, z. B. Kiosk-Mode am Wanddisplay)
  _applyBack() {
    const c = this._config, b = this.shadowRoot && this.shadowRoot.querySelector(".back");
    if (!b || !c.back || !c.back.path) return;
    const r = this.getBoundingClientRect();
    const m = c.back_show || "auto";
    const show = m === "always" || (m === "auto" && r.height > 0 && r.top + (window.scrollY || 0) < 40);
    if (b.hidden === show) b.hidden = !show;
  }

  _update() {
    const r = this.shadowRoot;
    if (!r || !r.querySelector(".bar")) return;
    [...r.querySelector(".bar").children].forEach((b, i) => {
      b.setAttribute("aria-selected", String(i === this._sel));
      b.tabIndex = i === this._sel ? 0 : -1;
    });
    this._show(this._sel);
  }

  async _show(i) {
    const body = this.shadowRoot && this.shadowRoot.querySelector(".body");
    if (!body) return;
    let el = this._cards.get(i);
    if (!el) {
      if (this._creating === i) return;
      this._creating = i;
      try { el = await this._create(this._config.tabs[i].card || {}); }
      finally { this._creating = null; }
      if (this._cards.has(i)) el = this._cards.get(i);
      else { this._cards.set(i, el); el.dataset.i = i; body.appendChild(el); }
    }
    for (const [k, e] of this._cards) e.hidden = k !== this._sel;
    if (this._hass && i === this._sel) el.hass = this._hass;
  }

  async _create(cfg) {
    // HA-eigene Fabrik (kann alle Kartentypen inkl. Fehlerkarte); Testseite ohne HA: direkt erzeugen
    if (window.loadCardHelpers) {
      try { const h = await window.loadCardHelpers(); return h.createCardElement(cfg); } catch (e) { console.warn("[reiter-card]", e); }
    }
    const tag = String(cfg.type || "").startsWith("custom:") ? cfg.type.slice(7) : `hui-${cfg.type}-card`;
    if (customElements.whenDefined) await Promise.race([customElements.whenDefined(tag), new Promise((r) => setTimeout(r, 3000))]);
    const el = document.createElement(tag);
    try { el.setConfig(cfg); } catch (e) { const d = document.createElement("div"); d.className = "err"; d.textContent = `Karte „${cfg.type}“: ${e.message}`; return d; }
    return el;
  }
}

const RC_CSS = `
:host { display: block; }
.row { display: flex; gap: 8px; align-items: stretch; margin: 0 0 10px; }
.row .bar { flex: 1; margin: 0; min-width: 0; }
.back { font: inherit; font-size: 14px; padding: 8px 14px; border-radius: 12px; border: 1px solid var(--primary-color, #03a9f4); background: color-mix(in srgb, var(--primary-color, #03a9f4) 10%, transparent); color: var(--primary-color, #03a9f4); cursor: pointer; white-space: nowrap; }
.back[hidden] { display: none; }
.bar { display: flex; gap: 2px; padding: 3px; margin: 0 0 10px; border-radius: 12px; background: rgba(127,127,127,.12); overflow-x: auto; scrollbar-width: none; }
.bar::-webkit-scrollbar { display: none; }
.bar button { flex: 1 1 0; min-width: max-content; display: inline-flex; align-items: center; justify-content: center; gap: 6px; font: inherit; font-size: 14px; padding: 8px 12px; border: 0; border-radius: 9px; background: none; color: var(--secondary-text-color); cursor: pointer; white-space: nowrap; --mdc-icon-size: 18px; }
.bar button:hover { color: var(--primary-text-color); }
.bar button[aria-selected=true] { background: var(--card-background-color, #fff); color: var(--primary-text-color); font-weight: 500; box-shadow: 0 1px 3px rgba(0,0,0,.15); }
.bar button:focus-visible { outline: 2px solid var(--primary-color, #03a9f4); outline-offset: 1px; }
.body > [hidden] { display: none !important; }
.err { padding: 16px; color: var(--error-color, #c00); }
`;

if (!customElements.get("reiter-card")) {
  customElements.define("reiter-card", ReiterCard);
  window.customCards = window.customCards || [];
  window.customCards.push({ type: "reiter-card", name: "Reiter", description: "Mehrere Karten mit Reitern zum Umschalten", preview: false });
  console.info(`%c REITER-CARD %c ${RC_VERSION} `, "background:#5B5FD6;color:#fff;font-weight:600", "background:#333;color:#fff");
}
