# Legal Document Templater

A full-stack application that transforms legal documents into reusable templates and enables intelligent document drafting using AI.

## Features

- **Document Upload**: Upload DOCX/PDF files and automatically extract variables using Gemini AI
- **Template Matching**: Find the right template based on natural language queries
- **Smart Q&A**: AI-generated human-friendly questions for missing variables
- **Draft Generation**: Generate complete documents from templates with variable substitution
- **Web Search (Bonus)**: Automatically search web for similar documents when no local template matches (exa.ai)

## Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Python, FastAPI, SQLAlchemy |
| Frontend | Next.js 14, TypeScript, Tailwind CSS |
| Database | PostgreSQL |
| AI/LLM | Google Gemini API |
| Web Search | exa.ai (Bonus Feature) |

## Quick Start

### Prerequisites
- Python 3.9+
- Node.js 18+
- Docker (for PostgreSQL)
- Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey)
- exa.ai API key (optional, for bonus feature)

### 1. Start Database

```bash
docker run -d \
  --name legal-doc-postgres \
  -e POSTGRES_USER=legal_user \
  -e POSTGRES_PASSWORD=legal_pass \
  -e POSTGRES_DB=legal_templates \
  -p 5432:5432 \
  postgres:16
```

### 2. Setup Backend

```bash
cd backend
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

### 3. Setup Frontend

```bash
cd frontend
npm install
npm run dev
```

### 4. Access Application

Open http://localhost:3000

## Environment Variables

**Backend (.env)**
```env
GEMINI_API_KEY=your_gemini_api_key
EXA_API_KEY=your_exa_api_key          # Optional - for bonus feature
DATABASE_URL=postgresql://legal_user:legal_pass@localhost:5432/legal_templates
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/upload` | Upload and process document |
| POST | `/api/templates` | Create template |
| GET | `/api/templates` | List templates |
| POST | `/api/drafts/match` | Find matching templates |
| POST | `/api/drafts/questions` | Get questions for template |
| POST | `/api/drafts/generate` | Generate draft |
| GET | `/api/drafts/history` | Get draft history |

## Project Structure

```
legal-doc-templater/
├── backend/
│   ├── app/
│   │   ├── main.py           # FastAPI app
│   │   ├── models.py         # Database models
│   │   ├── schemas.py        # Pydantic schemas
│   │   ├── services/         # Business logic (Gemini, Exa, etc.)
│   │   └── routes/           # API endpoints
│   └── requirements.txt
├── frontend/
│   ├── app/                  # Next.js pages
│   ├── components/           # React components
│   └── lib/                  # API client
└── test_documents/           # Sample documents for testing
```

## Architecture Flow

```
Upload Document → Parse (DOCX/PDF) → Extract Variables (Gemini) → Save Template
                                                                        ↓
User Query → Classify (Gemini) → Match Templates → Pre-fill Variables → Generate Questions
                                                                        ↓
                                        Answer Questions → Generate Draft → Save to History
```

## Bonus Feature: Web Search

When no local template matches the user query, the system automatically:
1. Searches the web using exa.ai
2. Displays found documents
3. Allows user to create template from web document
4. Continues with normal draft flow

## License

Created for take-home assignment.
