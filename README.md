# DesignPilot AI: Agentic Design-System Workflow Platform

DesignPilot AI is a full-stack portfolio project that turns UI and design-system change requests into structured implementation plans, retrieved product context, governance checks, rollout notes, and evaluation results.

The project is shaped around a real product-platform problem: design-led SaaS teams often need to translate design-system updates, content changes, and UX decisions across multiple screens and components without losing accessibility, consistency, release safety, or product context.

## What It Demonstrates

- Agentic workflow orchestration over design-system knowledge
- Retrieval over structured product/design documentation
- Source-grounded context with citations
- Structured AI outputs validated with Pydantic
- Mock LLM provider by default
- Optional OpenAI provider through environment variables
- Governance checks for accessibility, product review, and release ownership
- Cost and token-estimation hooks for observability
- Evaluation harness for workflow quality
- Markdown export for implementation handoff
- FastAPI backend with Swagger docs
- React + TypeScript dashboard
- Pytest coverage and GitHub Actions CI

## Real Use Case

A product team wants to update checkout payment error messaging. The change sounds small, but it touches content style, design-system behavior, support tickets, accessibility, analytics, and release risk.

DesignPilot AI retrieves relevant guidance, generates a structured implementation plan, lists acceptance checks, identifies review gates, estimates model usage, and creates a Markdown handoff.

## Architecture

```mermaid
flowchart TD
    A["Design Change Request"] --> B["Workflow Orchestrator"]
    B --> C["Knowledge Retrieval"]
    D["Design-System Docs"] --> C
    E["UX Research / Content / Accessibility Docs"] --> C
    C --> F["LLM Provider Layer"]
    F --> G["Structured Design Plan"]
    G --> H["Governance Checks"]
    G --> I["Cost / Token Observability"]
    G --> J["Eval Scoring"]
    H --> K["FastAPI Response"]
    I --> K
    J --> K
    K --> L["React Dashboard"]
    K --> M["Markdown Export"]
```

## Tech Stack

- Backend: Python, FastAPI, SQLAlchemy, Pydantic
- Database: SQLite
- AI layer: provider abstraction with mock default and optional OpenAI
- Retrieval: local keyword retrieval over chunked design/product documents
- Frontend: React, Vite, TypeScript
- Testing: Pytest
- CI/CD: GitHub Actions
- Export: Markdown

## API Endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/health` | API health and active provider |
| `POST` | `/api/documents` | Add design-system or product-context documentation |
| `GET` | `/api/documents` | List indexed documents |
| `POST` | `/api/retrieve` | Retrieve relevant context chunks |
| `POST` | `/api/design-change` | Run the agentic design-change workflow |
| `GET` | `/api/workflows` | List previous workflow runs |
| `GET` | `/api/workflows/{id}` | Get one workflow output |
| `GET` | `/api/workflows/{id}/export.md` | Export Markdown handoff |
| `POST` | `/api/evals/run` | Run sample workflow evals |

## Example Request

```json
{
  "title": "Improve checkout payment errors",
  "change_request": "Update checkout payment error messages and recovery guidance.",
  "target_area": "checkout",
  "user_segment": "buyers",
  "priority": "high"
}
```

## Example Output Sections

The workflow returns:

- Retrieved design/product context with citations
- Workflow step trace
- Impacted components
- Content updates
- Design token checks
- Implementation tasks
- Acceptance checks
- Risks
- Rollout plan
- Governance result
- Cost estimate
- Eval score
- Model metadata

## Run Backend

```powershell
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Swagger docs:

```text
http://127.0.0.1:8000/docs
```

## Run Frontend

```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

Frontend:

```text
http://127.0.0.1:5173
```

## Run Tests

```powershell
cd backend
python -m pytest -q
```

## Run Evals

```powershell
curl -X POST http://127.0.0.1:8000/api/evals/run
```

## Mock Mode vs OpenAI Mode

Default mode works without paid API keys:

```env
AI_PROVIDER=mock
OPENAI_API_KEY=
```

Optional OpenAI mode:

```env
AI_PROVIDER=openai
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=gpt-4o-mini
```

If OpenAI is not configured, the app automatically uses the deterministic mock provider.

## Project Structure

```text
designpilot-ai/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── database.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   └── services/
│   ├── tests/
│   └── requirements.txt
├── frontend/
│   ├── src/
│   └── package.json
├── .github/workflows/ci.yml
├── .env.example
└── README.md
```

## Future Improvements

- Add LangGraph as an optional orchestration backend
- Add AWS Bedrock provider support
- Add queue-based async workflow runs
- Add persisted observability events and cost dashboards
- Add design-token diff ingestion from JSON files
- Add role-based approval flows for governance gates
- Add scheduled eval regression reports

