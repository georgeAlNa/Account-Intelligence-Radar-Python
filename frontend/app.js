/**
 * Account Intelligence Radar — Main coordinator.
 * Wires the UI, API, progress, and renderer modules together.
 */

import { ApiClient }      from './js/api.js';
import { UIManager }      from './js/ui.js';
import { ProgressDisplay } from './js/progress.js';
import { ReportRenderer }  from './js/renderer.js';

// ── Instances ──────────────────────────────────────────────────

const POLL_INTERVAL = 3000;
const api      = new ApiClient();
const ui       = new UIManager();
const progress = new ProgressDisplay(ui.progressLog);
const renderer = new ReportRenderer();

let currentJobId = null;
let pollTimer    = null;
let lastProgressCount = 0;

// ── Tab switching ──────────────────────────────────────────────

ui.tabCompany.addEventListener('click',  () => ui.switchTab('company'));
ui.tabGeography.addEventListener('click', () => ui.switchTab('geography'));

// ── Form submission ────────────────────────────────────────────

document.querySelector('#form-company').addEventListener('submit', async (e) => {
    e.preventDefault();
    const payload = {
        mode: 'company',
        company_name: document.querySelector('#input-company-name').value.trim(),
        objective_prompt: document.querySelector('#input-company-objective').value.trim() || undefined,
    };
    if (!payload.company_name) return;
    await submitJob(payload);
});

document.querySelector('#form-geography').addEventListener('submit', async (e) => {
    e.preventDefault();
    const payload = {
        mode: 'geography',
        city: document.querySelector('#input-geo-city').value.trim() || undefined,
        country: document.querySelector('#input-geo-country').value.trim(),
        sector_keywords: document.querySelector('#input-geo-keywords').value.trim() || undefined,
        top_n: parseInt(document.querySelector('#input-geo-topn').value) || 5,
        objective_prompt: document.querySelector('#input-geo-objective').value.trim() || undefined,
    };
    if (!payload.country) return;
    await submitJob(payload);
});

async function submitJob(payload) {
    resetAll();
    ui.disableButtons();
    ui.show(ui.progressPanel);
    progress.addEntry('⏳ Submitting job…');

    try {
        const data = await api.createJob(payload);
        currentJobId = data.job_id;
        progress.addEntry(`📋 Job created: ${currentJobId}`);
        pollTimer = setInterval(() => pollJob(currentJobId), POLL_INTERVAL);
    } catch (err) {
        ui.showError(err.message);
    }
}

// ── Polling ────────────────────────────────────────────────────

async function pollJob(jobId) {
    try {
        const job = await api.getJobStatus(jobId);
        const entries = job.progress || [];
        for (let i = lastProgressCount; i < entries.length; i++) {
            progress.addEntry(entries[i].message, entries[i].timestamp);
        }
        lastProgressCount = entries.length;

        if (job.status === 'completed') {
            stopPolling();
            showResults(job);
        } else if (job.status === 'failed') {
            stopPolling();
            ui.showError(job.error || 'Pipeline failed.');
        }
    } catch (err) {
        console.error('Poll error:', err);
    }
}

function stopPolling() {
    if (pollTimer) clearInterval(pollTimer);
    pollTimer = null;
    ui.hide(ui.progressSpinner);
}

// ── Results ────────────────────────────────────────────────────

function showResults(job) {
    ui.hide(ui.errorPanel);
    ui.show(ui.resultsPanel);
    ui.enableButtons();

    const result = job.result;
    if (!result) {
        ui.resultsContent.innerHTML = '<p style="color: var(--text-muted)">No data returned.</p>';
        return;
    }

    if (job.mode === 'company') {
        ui.resultsTitle.textContent = `Intelligence Report: ${result.company_name || 'Company'}`;
        ui.resultsContent.innerHTML = renderer.renderCompany(result);
    } else {
        ui.resultsTitle.textContent = `Geography Report: ${result.query_city || ''} ${result.query_country || ''}`;
        ui.resultsContent.innerHTML = renderer.renderGeography(result);
    }
}

// ── Download ───────────────────────────────────────────────────

document.querySelector('#btn-download-json').addEventListener('click', () => downloadReport('json'));
document.querySelector('#btn-download-md').addEventListener('click',   () => downloadReport('md'));

async function downloadReport(fmt) {
    if (!currentJobId) return;
    try {
        const data = await api.downloadReport(currentJobId, fmt);
        let blob, filename;
        if (fmt === 'json') {
            blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
            filename = `report_${currentJobId}.json`;
        } else {
            blob = new Blob([data.markdown || ''], { type: 'text/markdown' });
            filename = `report_${currentJobId}.md`;
        }
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
    } catch (err) {
        console.error('Download error:', err);
        alert('Download failed: ' + err.message);
    }
}

// ── New Search / Retry ─────────────────────────────────────────

document.querySelector('#btn-new-search').addEventListener('click', resetAll);
document.querySelector('#btn-error-retry').addEventListener('click', resetAll);

function resetAll() {
    currentJobId = null;
    if (pollTimer) clearInterval(pollTimer);
    pollTimer = null;
    lastProgressCount = 0;
    ui.resetUI();
}
