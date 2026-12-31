# Skill-Gap-to-Job Matching Agent

An Explainable AI agent that parses candidate profiles (Resume PDF, Images, Text, or Voice), retrieves relevant jobs, deterministically calculates match scores, identifies skill gaps, recommends training, and simulates opportunity unlock if you learn new skills.

## Features
- **Explainable-by-Design**: Every score, gap, and recommendation has verifiable evidence.
- **Deterministic Scoring**: LLM is used for extraction and summarization, not for hallucinating scores. Match scores are strictly computed using Cosine Similarity on embeddings (SentenceTransformers) + weighted parameters.
- **Opportunity Simulator**: Counterfactual analysis ("What if I learn FastAPI?").
- **Multi-modal Input**: PyMuPDF for PDFs, Tesseract for OCR images, SpeechRecognition for voice, and free-form text.
- **Agent Orchestration**: LangGraph coordinates Profile, Retrieval, Matching, Gap, and Training Agents.

## Tech Stack
- Streamlit, Python
- LangGraph
- Gemini 2.5 Flash (`google-genai` SDK)
- SentenceTransformers (`all-MiniLM-L6-v2`) + FAISS
- PyMuPDF, PyTesseract, SpeechRecognition
- SQLite (for persistence scaling)

## Prerequisites
- Python 3.10+
- **Tesseract OCR**: Must be installed on your system if you want to use image parsing. On Windows, you can install it using Chocolatey: `choco install tesseract -y`. On macOS: `brew install tesseract`. On Ubuntu: `sudo apt install tesseract-ocr`.
- **Microphone**: For voice input via PyAudio/SpeechRecognition.

## Setup Instructions

1. **Clone & Environment**:
```bash
python -m venv .venv
# On Windows:
.\.venv\Scripts\activate
# On Mac/Linux:
source .venv/bin/activate
```

2. **Install Dependencies**:
```bash
pip install -r requirements.txt
```

3. **Environment Variables**:
Rename `.env.example` to `.env` and fill in your Gemini API key (and Adzuna keys if you have them, otherwise it uses demo fallback).
```
GEMINI_API_KEY=your_key_here
DEMO_MODE=true
```

4. **Initialize Database** (Optional, for creating tables):
```bash
python models/database.py
```

## Running the Application

```bash
streamlit run app.py
```

## Testing & Evaluation

Run the test suite using pytest to verify the deterministic matching algorithms:
```bash
pytest tests/
```

## Known Limitations
- The Voice Input fallback uses `SpeechRecognition`'s free Google Web Speech API which has a rate limit and requires an internet connection. `PyAudio` installation on Windows sometimes requires Microsoft Visual C++ Build Tools.
- In `DEMO_MODE=true`, Adzuna Live API is bypassed, and the application uses a curated local `jobs.json` file.
