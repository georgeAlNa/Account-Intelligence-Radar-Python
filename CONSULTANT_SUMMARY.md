# Account Intelligence Radar — Consultant Summary

## Problem Statement

Enterprise sales and business development teams need rapid, structured intelligence on target companies and geographic markets before initiating outreach. Manual research is time-consuming (~2–4 hours per company) and inconsistent. This tool automates the discovery-to-report pipeline, delivering consistent structured output in minutes.

## Solution

A web application that orchestrates three best-of-breed APIs in a pipeline:

1. **DuckDuckGo** (Discovery) — Web search to find relevant pages about a company or region (free, no API key)
2. **Gemini LLM** (Decision) — AI selects the most valuable URLs and extracts company names
3. **Firecrawl** (Acquisition) — Structured data extraction from selected web pages

Output: Structured JSON + formatted Markdown reports containing company identifiers, business units, products, target industries, leadership signals, strategic initiatives, and evidence URLs.

## Architecture Decisions

| Decision                      | Rationale                                                   |
| ----------------------------- | ----------------------------------------------------------- |
| FastAPI + Background Tasks    | Non-blocking I/O; built-in async; auto-generated API docs   |
| In-memory job store           | Zero infrastructure; sufficient for demo/prototype          |
| DeepSeek via OpenAI SDK       | API-compatible; cost-effective; no vendor lock-in           |
| Static frontend served by API | Single deployment unit; no CORS; simple `uvicorn` launch    |
| No LinkedIn scraping          | Compliance-safe; provides manual search suggestions instead |

## Key Risks & Mitigations

| Risk                                | Mitigation                                    |
| ----------------------------------- | --------------------------------------------- |
| API rate limits                     | Exponential backoff + retry logic             |
| DeepSeek 402 (insufficient balance) | Explicit error message guiding user to top up |
| Empty SERP results                  | Graceful degradation with minimal report      |
| Firecrawl extraction failure        | Partial results returned; user notified       |
| LLM returns invalid JSON            | Regex fallback + SERP link fallback           |

## Next Improvements

1. **Persistent storage** — Redis or PostgreSQL for job history and caching
2. **Batch processing** — Upload CSV of companies for bulk analysis
3. **Scheduled refreshes** — Automated periodic re-analysis of tracked accounts
4. **Team collaboration** — Multi-user support with report sharing
5. **PDF export** — Professional PDF report generation
6. **CRM integration** — Push reports to Salesforce, HubSpot, etc.
