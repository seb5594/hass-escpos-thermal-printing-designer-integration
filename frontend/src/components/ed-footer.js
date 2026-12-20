import { LitElement, css, html } from "lit";
import "@material/web/button/outlined-button.js";
import { layoutStyles, themeTokens } from "../theme.js";

export const LINKS = {
  projects: "https://github.com/seb5594/Home-Assistant-Hub",
  support: "https://PayPal.me/seb5594",
  repository: "https://github.com/seb5594/hass-escpos-thermal-printing-designer-integration",
  author: "https://github.com/seb5594",
}

/** Credit line, three link buttons and the installed version. */
export class EdFooter extends LitElement {
  static properties = { t: { attribute: false }, version: { type: String }, fab: { type: Boolean } };

  static styles = [
    themeTokens,
    layoutStyles,
    css`
      :host {
        display: block;
      }
      footer {
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 12px;
        padding: 24px 16px calc(32px + var(--ed-bottom-inset));
        text-align: center;
        font-size: 0.875rem;
      }
      :host([fab]) footer {
        padding-bottom: calc(96px + var(--ed-bottom-inset));
      }
      a.credit {
        color: var(--ed-text-muted);
        text-decoration: none;
      }
      a.credit:hover {
        color: var(--ed-primary);
        text-decoration: underline;
      }
      .links {
        display: flex;
        flex-wrap: wrap;
        justify-content: center;
        gap: 8px;
      }
      /* Shared Home Assistant web UI footer standard. */
      .app-footer-attribution { display:flex; flex-wrap:wrap; justify-content:center; gap:8px 12px; }
      .app-footer-attribution .credit { display:inline-block; }
      .app-footer-actions { display:flex; flex-wrap:wrap; justify-content:center; gap:8px; }
      @media (max-width:560px) { .app-footer-actions, .app-footer-attribution { flex-direction:column; align-items:stretch; } }
      .version {
        color: var(--ed-text-muted);
        font-size: 0.75rem;
      }
    `,
  ];

  render() {
    const { t } = this;
    return html`<footer>
      ${this.version ? html`<div class="version">${t("footer.version")} ${this.version}</div>` : ""}
      <div class="links app-footer-actions">
        <md-outlined-button href=${LINKS.projects} target="_blank" rel="noopener noreferrer"
          >Take a look at my other Home Assistant Projects!</md-outlined-button
        >
        <md-outlined-button href=${LINKS.support} target="_blank" rel="noopener noreferrer"
          >☕ Support my work 🍺</md-outlined-button
        >
      </div>
      <div class="app-footer-attribution">
        <a class="credit" href=${LINKS.repository} target="_blank" rel="noopener noreferrer">Application developed by seb5594 (Sebastian Schmidt)</a>
        <a class="credit" href=${LINKS.author} target="_blank" rel="noopener noreferrer">Made with ❤️‍🔥 in Germany 🇩🇪</a>
      </div>
    </footer>`;
  }
}
customElements.define("ed-footer", EdFooter);
