/**
 * Report Renderer — generates HTML for company and geography reports.
 */
export class ReportRenderer {

    renderCompany(r) {
        let html = '';
        html += this._renderIdentifiers(r);
        html += this._renderList('Business Units', r.business_units);
        html += this._renderList('Products & Services', r.products_and_services);
        html += this._renderList('Target Industries', r.target_industries);
        html += this._renderExecutives(r.executives);
        html += this._renderInitiatives(r.strategic_initiatives);
        html += this._renderLinkedIn(r.linkedin_search_suggestion);
        html += this._renderEvidence(r.evidence_urls);
        return html;
    }

    renderGeography(r) {
        let html = '';

        // Query info
        html += `<div class="report-section">
            <h3 class="report-section__title">Query Parameters</h3>
            <div class="report-kv">
                ${r.query_city ? `<span class="report-kv__key">City</span><span class="report-kv__value">${this._esc(r.query_city)}</span>` : ''}
                <span class="report-kv__key">Country</span><span class="report-kv__value">${this._esc(r.query_country)}</span>
                ${r.query_keywords ? `<span class="report-kv__key">Keywords</span><span class="report-kv__value">${this._esc(r.query_keywords)}</span>` : ''}
            </div>
        </div>`;

        // Discovered companies
        if (r.discovered_companies?.length) {
            html += `<div class="report-section">
                <h3 class="report-section__title">Discovered Companies</h3>
                <div class="discovered-list">
                    ${r.discovered_companies.map(c => `<div class="discovered-list__item">${this._esc(c)}</div>`).join('')}
                </div>
            </div>`;
        }

        // Individual reports
        if (r.company_reports?.length) {
            for (const cr of r.company_reports) {
                html += `<div class="company-card">
                    <div class="company-card__header">${this._esc(cr.company_name)}</div>
                    ${this.renderCompany(cr)}
                </div>`;
            }
        }

        return html;
    }

    // ── Section renderers ──────────────────────────────────────

    _renderIdentifiers(r) {
        return `<div class="report-section">
            <h3 class="report-section__title">Company Identifiers</h3>
            <div class="report-kv">
                <span class="report-kv__key">Name</span>
                <span class="report-kv__value">${this._esc(r.company_name)}</span>
                ${r.headquarters ? `<span class="report-kv__key">HQ</span><span class="report-kv__value">${this._esc(r.headquarters)}</span>` : ''}
                ${r.industry ? `<span class="report-kv__key">Industry</span><span class="report-kv__value">${this._esc(r.industry)}</span>` : ''}
            </div>
        </div>`;
    }

    _renderList(title, items) {
        if (!items?.length) return '';
        return `<div class="report-section">
            <h3 class="report-section__title">${title}</h3>
            <ul class="report-list">${items.map(b => `<li>${this._esc(b)}</li>`).join('')}</ul>
        </div>`;
    }

    _renderExecutives(executives) {
        if (!executives?.length) return '';
        return `<div class="report-section">
            <h3 class="report-section__title">Leadership Signals</h3>
            <div class="report-exec">
                ${executives.map(e => `
                    <div class="report-exec__item">
                        <span class="report-exec__name">${this._esc(e.name)}</span>
                        <span class="report-exec__title">${this._esc(e.title)}</span>
                    </div>
                `).join('')}
            </div>
        </div>`;
    }

    _renderInitiatives(initiatives) {
        if (!initiatives?.length) return '';
        return `<div class="report-section">
            <h3 class="report-section__title">Strategic Initiatives</h3>
            ${initiatives.map(si => `
                <div class="report-initiative">
                    <div class="report-initiative__name">${this._esc(si.initiative)}</div>
                    <div class="report-initiative__desc">${this._esc(si.description)}</div>
                </div>
            `).join('')}
        </div>`;
    }

    _renderLinkedIn(suggestion) {
        if (!suggestion) return '';
        return `<div class="report-section">
            <h3 class="report-section__title">LinkedIn Search Suggestion</h3>
            <div class="report-linkedin">${this._esc(suggestion)}</div>
        </div>`;
    }

    _renderEvidence(urls) {
        if (!urls?.length) return '';
        return `<div class="report-section">
            <h3 class="report-section__title">Evidence Sources</h3>
            <ul class="report-urls">
                ${urls.map((u, i) => `<li>${i + 1}. <a href="${this._esc(u)}" target="_blank" rel="noopener">${this._esc(u)}</a></li>`).join('')}
            </ul>
        </div>`;
    }

    // ── Utility ────────────────────────────────────────────────

    _esc(str) {
        if (!str) return '';
        const div = document.createElement('div');
        div.textContent = str;
        return div.innerHTML;
    }
}
