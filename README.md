# LLM Council 🏛️

**Multi-model deliberation pipeline. Ask one question, get wisdom from many.**

> Instead of trusting a single AI model, LLM Council convenes multiple models to deliberate — like a panel of experts reaching consensus.

![Screenshot](docs/screenshot.png) <!-- placeholder -->

## How It Works — 3 Stages

### 🎤 Stage 1: Independent Opinions
Your question is sent to multiple LLM models simultaneously. Each model responds independently, with no knowledge of the others' answers. This eliminates groupthink and captures diverse perspectives.

### 🔍 Stage 2: Anonymized Peer Review
Each model receives the anonymized opinions from Stage 1 and critiques them — identifying strengths, weaknesses, and blind spots. Models don't know which response is theirs, ensuring honest evaluation.

### 👑 Stage 3: Chairman Synthesis
A designated "chairman" model receives all opinions and reviews, then synthesizes a final, well-reasoned answer that incorporates the best insights from the entire council.

## Quick Start

```bash
# 1. Clone
git clone https://github.com/BomBiggy/llm-council.git
cd llm-council

# 2. Configure
cp .env.example .env
# Edit .env and add your OpenRouter API key

# 3. Install deps
pip install fastapi uvicorn httpx python-dotenv sse-starlette
cd frontend && npm install && cd ..

# 4. Run
./start.sh
```

- **Backend:** http://localhost:8001
- **Frontend:** http://localhost:5173

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | **FastAPI** (Python) |
| Frontend | **React** + **Vite** |
| LLM Gateway | **OpenRouter** (access 100+ models) |
| Streaming | Server-Sent Events (SSE) |

## Configuration

Edit `.env` at the project root:

```env
OPENROUTER_API_KEY=your-key-here
```

### Models

Models are configured in `backend/config.py`. By default, the council includes a diverse set of models (Claude, GPT, Gemini, etc.). You can customize:

- **Council members** — which models participate in deliberation
- **Chairman model** — which model synthesizes the final answer (default: Claude)
- **OpenRouter API key** — required, get one at [openrouter.ai](https://openrouter.ai)

## Project Structure

```
llm-council/
├── backend/
│   ├── config.py        # Settings & model list
│   ├── council.py       # 3-stage orchestration logic
│   ├── main.py          # FastAPI routes & SSE
│   ├── openrouter.py    # OpenRouter API client
│   └── storage.py       # Session persistence
├── frontend/
│   ├── src/
│   │   ├── components/  # Stage1, Stage2, Stage3, Sidebar, ChatInterface
│   │   ├── App.jsx      # Main app
│   │   └── api.js       # API client
│   └── vite.config.js
├── start.sh             # One-command startup
└── .env                 # API keys (not committed)
```

## Author

**BomBiggy.eth**

---

*Built with ☕ and a council of AIs.*
