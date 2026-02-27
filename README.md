# Account Intelligence Radar 🎯

> Turn a company name **or** a geography into an actionable intelligence report — powered by **DuckDuckGo → Google Gemini LLM → Firecrawl Extract** pipeline.

## ✨ Features

- **Company Mode** — Enter a company name and get a structured intelligence report with HQ, business units, products, leadership signals, strategic initiatives, and evidence URLs.
- **Geography Mode** — Enter a city/country/sector and discover top companies in that region, each with their own full report.
- **Real-time Progress** — Watch the pipeline execute step-by-step with live status updates.
- **Download Reports** — Export results as JSON or Markdown for sharing.
- **Premium UI** — Dark-themed glassmorphism design with smooth animations.

## 🏗️ Architecture

```text
┌─────────────┐      ┌──────────────────┐      ┌──────────────┐
│   Frontend  │ ───▶ │  FastAPI Backend │ ───▶ │  Background  │
│  (HTML/JS)  │ ◀─── │   POST /api/jobs │      │    Pipeline  │
└─────────────┘      │   GET  /api/jobs │      └───────┬──────┘
                     └──────────────────┘              │
                                                       ▼
                                            ┌──────────────────┐
                                            │  1. DuckDuckGo   │
                                            │  2. Gemini LLM   │
                                            │  3. Firecrawl    │
                                            └──────────────────┘
```

## 📁 System Components Explained

The system is separated into a **FastAPI backend** and a **vanilla HTML/JS frontend**.

### 1. Backend (`/backend`)

The backend is built with FastAPI to leverage its high performance and asynchronous capabilities.

- **`main.py`**: The application entry point. It initializes the FastAPI application, configures CORS, mounts the static frontend files, and includes the API routers.
- **`config.py`**: Centralized configuration management using `pydantic-settings`. It loads variables from the `.env` file (like `GEMINI_API_KEY`, `FIRECRAWL_API_KEY`) and defines defaults.
- **`dependencies.py`**: Dependency Injection container. It wires together the configurations, APIs, services, and pipeline components so they can be easily injected into routes.
- **`job_manager.py`**: A thread-safe, in-memory store that tracks the status and progress of background generation jobs. It handles storing job logs and outputs logic.
- **`models/`**: Contains Pydantic data models for the API.
  - `requests.py`/`job.py` Handle the REST API request/response structures.
  - `reports.py` Defines the strict validation schema for the final generated intelligence report.
- **`routes/jobs.py`**: The main API endpoints that the frontend calls (Creating a job, polling a job's progress, downloading reports).
- **`services/`**: The Core logic layer:
  - `serp_service.py`: Queries DuckDuckGo to find relevant company URLs.
  - `llm_client.py` & `llm_service.py`: Interfaces with the Google Gemini API to parse HTML content, extract structured data, and identify key company features based on prompts.
  - `firecrawl_service.py`: Uses Firecrawl to scrape main content from gathered URLs.
  - `report_persistence.py` & `markdown_renderer.py`: Handles saving the final structures to disk in JSON and Markdown forms.
- **`pipeline/`**: The orchestration layer.
  - `company_pipeline.py`: Defines the step-by-step process for a single company (Search -> Scrape -> LLM Extract).
  - `geography_pipeline.py`: Uses the LLM to identify companies in a region, then loops over them using the `company_pipeline`.

### 2. Frontend (`/frontend`)

The frontend is built using standard web technologies with a modern dark aesthetics.

- **`app.js`**: The main coordinator that ties UI events to API calls.
- **`api.js`**: A wrapper to make fetch calls to the backend endpoints cleanly.
- **`ui.js` & `progress.js`**: Manages the DOM state, rendering the loading terminal, the stepper UI, and showing success/error toasts.
- **`renderer.js`**: Takes the structured JSON payload from the backend and builds the beautiful HTML grid report for the dashboard.
- **`style.css`**: Defines all the CSS variables, animations, glassmorphism UI components, and responsive grid layouts.

## 🚀 How to Run the Project Locally

Follow these step-by-step instructions to get the project running on your machine.

### Prerequisites

- Python 3.11 or higher installed on your system.
- An API Key for [Google Gemini](https://aistudio.google.com/).
- An API Key for [Firecrawl](https://firecrawl.dev/).
- _(Search uses DuckDuckGo which is free and requires no API key)_

### Step 1: Clone and setup the environment

Open your terminal and navigate to the project folder, then set up your virtual Python environment to install dependencies isolatedly.

```bash
# 1. Navigate to the project directory
cd account-intelligence-radar

# 2. Create a virtual environment named `.venv`
python -m venv .venv

# 3. Activate the virtual environment
# On Windows (PowerShell):
.venv\Scripts\Activate.ps1
# On Windows (Command Prompt):
.venv\Scripts\activate.bat
# On macOS/Linux:
source .venv/bin/activate

# 4. Install all required dependencies
pip install -r requirements.txt
```

### Step 2: Configure Environment Variables

The application relies on private API keys that shouldn't be hardcoded into the source code.

```bash
# 1. Copy the example configuration file
copy .env.example .env

# 2. Open the newly created `.env` file in your code editor and add your keys:
# GEMINI_API_KEY=your_gemini_key_here
# FIRECRAWL_API_KEY=your_firecrawl_key_here
```

### Step 3: Start the Server

Now that everything is installed and configured, you can start the FastAPI web server.

```bash
# Run the application using uvicorn (the ASGI server)
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

### Step 4: Use the Application

1. Open your web browser.
2. Navigate to **http://localhost:8000**.
3. You should see the sleek UI! Choose between Company or Geography mode, type your query, and let the Radar scan the web for intelligence.

## ⚙️ Configuration Overrides

You can control advanced parameters by adding them to your `.env` file:

| Variable              | Description                          | Default Value      |
| --------------------- | ------------------------------------ | ------------------ |
| `GEMINI_API_KEY`      | Gemini API key                       | _(required)_       |
| `FIRECRAWL_API_KEY`   | Firecrawl API key                    | _(required)_       |
| `LLM_MODEL`           | Model name to use                    | `gemini-2.5-flash` |
| `LLM_TIMEOUT`         | Time before LLM request times out    | `60` seconds       |
| `MAX_URLS_TO_EXTRACT` | Number of URLs to scrape per company | `5`                |
| `GEO_TOP_N`           | Default companies listed in Geo Mode | `5`                |

## 🔌 Core API Endpoints

If you want to consume this service programmatically, the backend exposes a REST API:

| Method | Path                           | Description                                      |
| ------ | ------------------------------ | ------------------------------------------------ |
| `POST` | `/api/jobs`                    | Submits a new intelligence job to the queue.     |
| `GET`  | `/api/jobs/{id}`               | Poll for job execution logs, status, and output. |
| `GET`  | `/api/jobs/{id}/download/json` | Fetches the final generated JSON payload.        |
| `GET`  | `/api/jobs/{id}/download/md`   | Fetches the final generated Markdown content.    |
| `GET`  | `/api/health`                  | Quick server health check.                       |
