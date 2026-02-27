/**
 * Progress Display — manages the progress log panel.
 */
export class ProgressDisplay {
    constructor(logEl) {
        this._logEl = logEl;
    }

    addEntry(message, timestamp) {
        const div = document.createElement('div');
        div.className = 'progress-entry';
        div.innerHTML = `
            <span class="progress-entry__time">${this._formatTime(timestamp) || 'now'}</span>
            <span class="progress-entry__msg">${this._escapeHtml(message)}</span>
        `;
        this._logEl.appendChild(div);
        this._logEl.scrollTop = this._logEl.scrollHeight;
    }

    _formatTime(isoStr) {
        if (!isoStr) return '';
        try {
            const d = new Date(isoStr);
            return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });
        } catch { return ''; }
    }

    _escapeHtml(str) {
        if (!str) return '';
        const div = document.createElement('div');
        div.textContent = str;
        return div.innerHTML;
    }
}
