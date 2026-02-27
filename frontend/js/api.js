/**
 * API Client — handles all HTTP communication with the backend.
 */
export class ApiClient {
    constructor(baseUrl = window.location.origin) {
        this._base = baseUrl;
    }

    async createJob(payload) {
        const res = await fetch(`${this._base}/api/jobs`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload),
        });
        if (!res.ok) {
            const err = await res.json().catch(() => ({}));
            throw new Error(err.detail || `HTTP ${res.status}`);
        }
        return res.json();
    }

    async getJobStatus(jobId) {
        const res = await fetch(`${this._base}/api/jobs/${jobId}`);
        if (!res.ok) throw new Error(`Poll failed: HTTP ${res.status}`);
        return res.json();
    }

    async downloadReport(jobId, fmt) {
        const res = await fetch(`${this._base}/api/jobs/${jobId}/download/${fmt}`);
        if (!res.ok) throw new Error(`Download failed: HTTP ${res.status}`);
        return res.json();
    }
}
