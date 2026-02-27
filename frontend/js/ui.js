/**
 * UI Manager — DOM helpers, tab switching, error display, and state reset.
 */
export class UIManager {
    constructor() {
        this._$ = (sel) => document.querySelector(sel);
        this._$$ = (sel) => document.querySelectorAll(sel);

        this.tabCompany      = this._$('#tab-company');
        this.tabGeography    = this._$('#tab-geography');
        this.tabIndicator    = this._$('#tab-indicator');
        this.panelCompany    = this._$('#panel-company');
        this.panelGeography  = this._$('#panel-geography');
        this.progressPanel   = this._$('#progress-panel');
        this.progressLog     = this._$('#progress-log');
        this.progressSpinner = this._$('#progress-spinner');
        this.resultsPanel    = this._$('#results-panel');
        this.resultsTitle    = this._$('#results-title');
        this.resultsContent  = this._$('#results-content');
        this.errorPanel      = this._$('#error-panel');
        this.errorMessage    = this._$('#error-message');
    }

    show(el) { el.style.display = ''; }
    hide(el) { el.style.display = 'none'; }

    switchTab(tab) {
        if (tab === 'company') {
            this.tabCompany.classList.add('tab--active');
            this.tabGeography.classList.remove('tab--active');
            this.tabIndicator.classList.remove('right');
            this.panelCompany.style.display = '';
            this.panelGeography.style.display = 'none';
        } else {
            this.tabGeography.classList.add('tab--active');
            this.tabCompany.classList.remove('tab--active');
            this.tabIndicator.classList.add('right');
            this.panelGeography.style.display = '';
            this.panelCompany.style.display = 'none';
        }
    }

    resetUI() {
        this.hide(this.progressPanel);
        this.hide(this.resultsPanel);
        this.hide(this.errorPanel);
        this.progressLog.innerHTML = '';
        this.resultsContent.innerHTML = '';
        this._$$('.btn--primary').forEach(btn => btn.disabled = false);
    }

    disableButtons() {
        this._$$('.btn--primary').forEach(btn => btn.disabled = true);
    }

    enableButtons() {
        this._$$('.btn--primary').forEach(btn => btn.disabled = false);
    }

    showError(msg) {
        this.hide(this.progressPanel);
        this.hide(this.resultsPanel);
        this.show(this.errorPanel);
        this.errorMessage.textContent = msg;
        this.enableButtons();
    }
}
