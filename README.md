# AI-First CRM – HCP Module

An AI-powered Customer Relationship Management system for pharmaceutical field representatives, featuring a **Log HCP Interaction** screen with both a structured form and a conversational AI chat interface.

## Architecture Overview

```
┌─────────────────────────────────────────────────────┐
│                   React + Redux                     │
│         (LogInteractionScreen, AIAssistant)          │
└──────────────────────┬──────────────────────────────┘
                       │ REST API (Axios)
┌──────────────────────▼──────────────────────────────┐
│                FastAPI Backend                       │
│  ┌───────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │ REST APIs │  │ LangGraph    │  │ SQLAlchemy   │  │
│  │           │  │ Agent + 5    │  │ ORM          │  │
│  │           │  │ Tools        │  │              │  │
│  └───────────┘  └──────┬───────┘  └──────┬───────┘  │
│                        │                 │          │
│                ┌───────▼───────┐  ┌──────▼───────┐  │
│                │ Groq LLM     │  │ PostgreSQL   │  │
│                │ gemma2-9b-it │  │ Database     │  │
│                │ llama-3.3-70b│  │              │  │
│                └───────────────┘  └──────────────┘  │
└─────────────────────────────────────────────────────┘
```

## Tech Stack

| Layer          | Technology                           |
|----------------|--------------------------------------|
| Frontend       | React 18, Redux Toolkit, Vite        |
| Backend        | Python, FastAPI                      |
| AI Framework   | LangGraph (agent + tool orchestration) |
| LLMs           | Groq – gemma2-9b-it, llama-3.3-70b-versatile |
| Database       | PostgreSQL with SQLAlchemy ORM       |
| Font           | Google Inter                         |

## LangGraph Agent – 5 Tools

| #  | Tool                   | Description                                                                                  |
|----|------------------------|----------------------------------------------------------------------------------------------|
| 1  | `log_interaction`      | Logs a new HCP interaction to the database with all structured fields                        |
| 2  | `edit_interaction`     | Modifies an existing interaction record by ID                                                |
| 3  | `suggest_followups`    | Uses LLM to generate 3-5 actionable follow-up recommendations based on interaction context  |
| 4  | `analyze_sentiment`    | Classifies HCP sentiment (positive/neutral/negative) with confidence score and reasoning     |
| 5  | `summarize_interaction`| Parses free-text interaction descriptions into structured data using LLM entity extraction    |

### Agent Flow

1. User sends a natural language message via the AI chat (e.g., "Met Dr. Smith, discussed OncoBoost efficacy, positive sentiment")
2. LangGraph agent receives the message and decides which tools to invoke
3. `summarize_interaction` extracts structured entities (HCP name, topics, sentiment, etc.)
4. `log_interaction` persists the data to PostgreSQL
5. `suggest_followups` generates AI-powered next-step recommendations
6. Results flow back to the frontend and auto-populate the form

## Project Structure

```
AIVOA/
├── backend/
│   ├── main.py              # FastAPI app with all endpoints
│   ├── agent.py             # LangGraph agent with 5 tools
│   ├── models.py            # SQLAlchemy database models
│   ├── schemas.py           # Pydantic request/response schemas
│   ├── database.py          # Database connection setup
│   ├── config.py            # Configuration (API keys, DB URL)
│   ├── requirements.txt     # Python dependencies
│   └── .env                 # Environment variables
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── LogInteractionScreen.jsx  # Main screen layout
│   │   │   ├── InteractionForm.jsx       # Structured form (left panel)
│   │   │   ├── AIAssistant.jsx           # Chat interface (right panel)
│   │   │   └── *.css                     # Component styles
│   │   ├── store/
│   │   │   ├── store.js                  # Redux store configuration
│   │   │   ├── interactionSlice.js       # Interaction state management
│   │   │   └── chatSlice.js              # Chat state management
│   │   ├── services/
│   │   │   └── api.js                    # Axios API client
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── index.css
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
│
└── README.md
```

## Setup & Installation

### Prerequisites

- Python 3.10+
- Node.js 18+
- PostgreSQL running locally
- Groq API key ([Get one here](https://console.groq.com/keys))

### 1. Database Setup

```bash
# Create the PostgreSQL database
psql -U postgres -c "CREATE DATABASE hcp_crm;"
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
# Edit .env and add your GROQ_API_KEY and DATABASE_URL

# Run the server
uvicorn main:app --reload --port 8000
```

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

The app will be available at **http://localhost:3000**

## API Endpoints

| Method | Endpoint                       | Description                    |
|--------|--------------------------------|--------------------------------|
| GET    | `/api/hcps`                    | List all HCPs                  |
| POST   | `/api/hcps`                    | Create a new HCP               |
| GET    | `/api/interactions`            | List all interactions           |
| POST   | `/api/interactions`            | Create interaction (form)       |
| PUT    | `/api/interactions/{id}`       | Update interaction              |
| DELETE | `/api/interactions/{id}`       | Delete interaction              |
| GET    | `/api/products`                | List products/materials         |
| POST   | `/api/chat`                    | Send message to AI agent        |
| POST   | `/api/chat/history`            | Chat with conversation history  |
| GET    | `/api/health`                  | Health check                    |

## Features

- **Dual Input**: Log interactions via structured form OR conversational AI chat
- **AI-Powered Summarization**: Natural language input is parsed into structured CRM data
- **Sentiment Analysis**: Automatic HCP sentiment detection from interaction notes
- **Smart Follow-ups**: AI generates actionable next-step recommendations
- **Auto-Form Population**: Chat-extracted data automatically fills the form
- **HCP Search**: Searchable HCP directory with specialty and institution info
- **Materials & Samples Tracking**: Track shared materials and distributed samples
- **Real-time Validation**: Form validation with visual feedback

## Environment Variables

| Variable       | Description                        | Example                                              |
|----------------|------------------------------------|------------------------------------------------------|
| `GROQ_API_KEY` | Your Groq API key                  | `gsk_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`               |
| `DATABASE_URL` | PostgreSQL connection string       | `postgresql://postgres:postgres@localhost:5432/hcp_crm` |
