# AI Data Analyst Agent 🤖📊

A production-quality full-stack AI application where users upload datasets (CSV or Excel) and interact with an intelligent agent that analyzes data, writes code, generates visualizations, and explains insights in plain English.

> **Portfolio Project** — Built to demonstrate senior AI engineering skills for roles at companies like Google, Apple, and top AI startups.

---

## ✨ Features

- **Smart Data Upload** — Drag-and-drop CSV/Excel with automatic schema introspection
- **Natural Language Queries** — Ask questions in plain English; the AI understands your intent
- **AI Code Generation** — GPT-4o writes pandas Python or DuckDB SQL to answer your question
- **Safe Code Execution** — All generated code runs in a RestrictedPython sandbox
- **Dynamic Visualizations** — Plotly charts (bar, line, scatter, pie, histogram, heatmap) generated automatically
- **Plain-English Explanations** — Key findings, anomalies, and recommendations explained clearly
- **Executive Dashboard** — Auto-generated metric cards and charts when you load a dataset

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                        Frontend                         │
│         Next.js 14 · TypeScript · Tailwind CSS         │
│      FileUpload · ChatInterface · Dashboard · Charts   │
└───────────────────────┬─────────────────────────────────┘
                        │ HTTP REST
┌───────────────────────▼─────────────────────────────────┐
│                        Backend                          │
│              FastAPI · Python 3.11                      │
│  /api/upload  ·  /api/chat  ·  /api/dashboard/{id}    │
└───────────────────────┬─────────────────────────────────┘
                        │
        ┌───────────────┼───────────────┐
        ▼               ▼               ▼
  ┌──────────┐   ┌────────────┐  ┌──────────────┐
  │ AI Agent │   │ Data Engine│  │ Viz Engine   │
  │ GPT-4o   │   │ Pandas +   │  │ Plotly JSON  │
  │ ReAct    │   │ DuckDB     │  │ dark theme   │
  │ 4 Tools  │   │ RestrictedP│  └──────────────┘
  └──────────┘   └────────────┘
```

### Agent Tool Loop

```
User Question
     │
     ▼
1. inspect_dataset()   → Schema, sample rows, dtypes
     │
     ▼
2. analyze_data()      → Python pandas code OR DuckDB SQL → executed safely
     │
     ▼
3. generate_chart()    → Plotly figure JSON (auto chart-type selection)
     │
     ▼
4. explain_insights()  → Plain-English explanation + key findings + recommendations
     │
     ▼
Final Response to User
```

---

## 📁 Project Structure

```
ai-data-analyst/
├── backend/
│   ├── main.py                    # FastAPI app factory
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── .env.example
│   ├── api/routes/
│   │   ├── upload.py              # POST /api/upload
│   │   ├── chat.py                # POST /api/chat
│   │   └── dashboard.py           # GET  /api/dashboard/{file_id}
│   ├── agents/
│   │   ├── orchestrator.py        # OpenAI function-calling loop
│   │   └── tools/
│   │       ├── inspect_tool.py
│   │       ├── analyze_tool.py
│   │       ├── chart_tool.py
│   │       └── explain_tool.py
│   ├── data_engine/
│   │   ├── loader.py              # CSV/Excel loading + caching
│   │   ├── executor.py            # RestrictedPython sandbox
│   │   └── duckdb_engine.py       # DuckDB SQL runner
│   ├── prompts/
│   │   └── system_prompt.py       # Agent persona + reasoning
│   ├── evaluation/
│   │   └── eval_runner.py         # Q&A evaluation suite
│   └── data/samples/
│       ├── factory_defects.csv
│       ├── sales_performance.csv
│       └── ecommerce_orders.csv
├── frontend/
│   ├── app/
│   │   ├── layout.tsx
│   │   ├── page.tsx               # Landing / upload page
│   │   └── analyze/page.tsx       # Chat + Dashboard tab view
│   ├── components/
│   │   ├── FileUpload.tsx
│   │   ├── ChatInterface.tsx
│   │   ├── ChartRenderer.tsx
│   │   └── Dashboard.tsx
│   ├── lib/api.ts                 # Typed API client
│   └── Dockerfile
├── docker-compose.yml
└── README.md
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 20+
- OpenAI API key

### 1. Clone & Configure

```bash
git clone https://github.com/xMohamedx2/AI-Data-Analyst-Agent
cd AI-Data-Analyst-Agent/ai-data-analyst
```

### 2. Backend Setup

```bash
cd backend
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY

python -m venv venv
source venv/bin/activate   # or venv\Scripts\activate on Windows
pip install -r requirements.txt

uvicorn main:app --reload --port 8000
```

Backend will be available at: http://localhost:8000  
API docs (Swagger): http://localhost:8000/docs

### 3. Frontend Setup

```bash
cd ../frontend
npm install
# .env.local already set to http://localhost:8000

npm run dev
```

Frontend will be available at: http://localhost:3000

### 4. Docker (Full Stack)

```bash
# From the ai-data-analyst/ directory
OPENAI_API_KEY=sk-your-key docker-compose up --build
```

---

## 🔌 API Reference

### `POST /api/upload`

Upload a CSV or Excel dataset.

**Request:** `multipart/form-data` with `file` field  
**Response:**
```json
{
  "file_id": "abc123",
  "filename": "factory_defects.csv",
  "size_bytes": 4096,
  "schema": {
    "row_count": 48,
    "column_count": 6,
    "columns": [{ "name": "week", "dtype": "object", ... }],
    "sample_rows": [...]
  }
}
```

### `POST /api/chat`

Send a question to the AI agent.

**Request:**
```json
{
  "file_id": "abc123",
  "message": "Why did defect rates increase last week?",
  "history": []
}
```
**Response:**
```json
{
  "text": "The East region saw a significant spike...",
  "code": "result = df.groupby('week')['defect_rate'].mean()",
  "chart_json": "{ ... plotly json ... }",
  "execution_result": [...],
  "tool_trace": [...]
}
```

### `GET /api/dashboard/{file_id}`

Auto-generate an executive dashboard.

**Response:** Metric cards, chart JSONs, and LLM-written overview.

---

## 💬 Example Prompts

See [`docs/sample_prompts.md`](docs/sample_prompts.md) for 15+ example prompts.

Quick examples:
- *"Why did defect rates increase last week?"*
- *"Show me the highest performing regions."*
- *"Detect anomalies in this dataset."*
- *"What percentage of orders were returned?"*
- *"Compare revenue across product categories with a chart."*

---

## 🧪 Sample Datasets

| Dataset | Description | Good questions to ask |
|---------|-------------|----------------------|
| `factory_defects.csv` | Weekly defect rates by region/line/shift | Defect trends, anomalies, worst regions |
| `sales_performance.csv` | Regional sales with revenue/target/category | Top performers, quota attainment, trends |
| `ecommerce_orders.csv` | Orders with revenue, discounts, returns | Return rates, category revenue, anomalies |

---

## 🔒 Security

- **RestrictedPython sandbox** — Generated code cannot access the filesystem, network, or system calls
- **File type validation** — Only `.csv`, `.xlsx`, `.xls` accepted
- **File size limit** — 50 MB maximum
- **CORS configured** — Only whitelisted origins can access the backend

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Next.js 14, TypeScript, Tailwind CSS |
| Charts | Plotly.js (react-plotly.js) |
| Backend | FastAPI, Python 3.11 |
| AI Agent | OpenAI GPT-4o, function calling |
| Data | Pandas, DuckDB |
| Sandbox | RestrictedPython |
| Container | Docker, Docker Compose |

---

## 📄 License

MIT — use freely for portfolio and production projects.