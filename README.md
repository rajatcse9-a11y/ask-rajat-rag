# Ask About Rajat: a RAG Portfolio Chatbot

An AI chatbot that answers questions about **Rajat**: his projects, skills, education and experience. Recruiters and visitors can simply ask, and the bot answers **only from Rajat's own data** (resume and portfolio files), with no guessing.

Built with **Retrieval-Augmented Generation (RAG)** using LangChain, FAISS, FastEmbed embeddings, Groq LLMs and a Streamlit chat UI.

> **Live demo:** _add your Streamlit Cloud link here after deployment_

## Features

- Chat interface with profile photo, social links and suggested questions
- Answers grounded in your own documents (PDF, Markdown, text)
- Streaming responses and short follow-up question support
- Automatic LLM fallback: tries `openai/gpt-oss-120b`, then `openai/gpt-oss-20b` (both on Groq's free tier)
- Vector index rebuilds automatically when files in `data/` change
- "Download Resume" button in the sidebar
- Per-session message limit to protect the API key on a public deployment

## How it works

```
data/ (resume.pdf, about.md, projects.md, ...)
        |
        v
  Load and split into chunks (700 characters, 120 overlap)
        |
        v
  Embeddings (BAAI/bge-small-en-v1.5)  -->  FAISS vector index (saved in index/)
        |
User question --> retrieve top 5 chunks --> prompt + context --> Groq LLM --> streamed answer
```

The prompt tells the model to answer only from the retrieved context. If the answer is not in the data, it says so instead of making something up.

## Tech stack

| Part | Tool |
|---|---|
| UI | Streamlit |
| RAG framework | LangChain |
| Vector store | FAISS |
| Embeddings | FastEmbed (ONNX) `BAAI/bge-small-en-v1.5`, light enough for small servers |
| LLM | Groq (`openai/gpt-oss-120b` / `openai/gpt-oss-20b`) |
| Language | Python 3.10+ |

## Project structure

```
ask-rajat-rag/
├── app.py                  # Streamlit chat UI
├── rag.py                  # RAG logic: loading, chunking, FAISS, Groq, model fallback
├── test_groq.py            # Quick test for your Groq API key and model
├── requirements.txt
├── .env.example            # Copy to .env and add your key
├── .streamlit/config.toml  # Streamlit settings (file watcher off to reduce lag)
├── assets/                 # Profile photo (jpg / png)
└── data/                   # Knowledge base: resume.pdf, about.md, projects.md, ...
```

## Run locally

```bash
git clone https://github.com/rajatcse9-a11y/ask-rajat-rag.git
cd ask-rajat-rag

python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS / Linux

pip install -r requirements.txt

cp .env.example .env            # Windows: copy .env.example .env
# open .env and add your key:  GROQ_API_KEY=your_key_here

streamlit run app.py
```

Get a free API key at [console.groq.com](https://console.groq.com) (no credit card needed). The first run downloads the embedding model and builds the index, so it takes a few minutes. Later runs are much faster.

To check your key and model without the app, run `python test_groq.py`.

## Configuration

| Setting | Where | Purpose |
|---|---|---|
| `GROQ_API_KEY` | `.env` or Streamlit secrets | Groq API key (required) |
| `GROQ_MODEL` | `.env` (optional) | Try your own model first |
| `SHOW_ADMIN=1` | `.env` (optional) | Shows a "Rebuild knowledge base" button and the active model name |
| Name, tagline, links, suggested questions | top of `app.py` | Personalize the UI |

## Make your own version

1. Replace the files in `data/` with your own (a resume PDF plus `.md` or `.txt` files such as `about`, `education`, `projects`, `skills`, `experience` and `faq`).
2. Put your photo in `assets/`.
3. Edit the settings at the top of `app.py` (name, tagline, links, suggested questions).
4. Update the system prompt in `rag.py` to use your name.

Tips for good answers: write in third person ("Rajat built..."), keep each project in a short self-contained section, and add an FAQ file with common recruiter questions.

## Deploy on Render

1. Push this repository to GitHub.
2. On [render.com](https://render.com), click **New, Web Service** and connect the repo.
3. Use these settings:
   - **Build command:** `pip install -r requirements.txt`
   - **Start command:** `streamlit run app.py --server.port $PORT --server.address 0.0.0.0 --server.headless true`
   - **Environment variables:** `GROQ_API_KEY` = your key, `PYTHON_VERSION` = `3.11.9`
4. Deploy. On the free plan the service sleeps after 15 minutes without visitors, so the first visit after a break takes about a minute.

## Deploy on Streamlit Community Cloud

1. Push this repository to GitHub.
2. On [share.streamlit.io](https://share.streamlit.io), create a new app from the repo with `app.py` as the main file.
3. In **Advanced settings, Secrets**, add:
   ```toml
   GROQ_API_KEY = "your_key_here"
   ```
4. Deploy. The first start takes a few minutes because the embedding model is downloaded.

## Privacy

The `data/` files are public if the repository is public. Do not include your phone number, home address or other private details in them.

## Limitations

- Answers are only as good as the files in `data/`. Missing information leads to "I don't have that information."
- The free Groq tier has rate limits, so very frequent questions can be throttled for a minute.

## Author

**Rajat**, B.Tech Computer Science student, aspiring ML Engineer.
GitHub: [rajatcse9-a11y](https://github.com/rajatcse9-a11y)