# EduRag — course-grounded AI teaching assistant

This deployment copy comes from the final presentation project, not the older GitHub implementation. The original Desktop folder remains untouched.

EduRag searches 2,626 passages from eight Stanford CME295 lectures and five Machine Learning units, then uses Groq to explain the relevant material with source references. The original dark interface, chat list, rename/delete controls, and lecture clips are retained.

## Run locally

Use Python 3.13:

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # only for a new checkout; do not overwrite an existing .env
# Edit .env privately and set GROQ_API_KEY.
python -m streamlit run UI/app.py
```

On the prepared Mac copy, double-click `run.command`, or open the folder in VS Code and use **Run EduRag**. The Python debugger extension is needed for the VS Code launch configuration. The terminal command works without it.

Without a Groq key, course search works but AI answers do not. The first search downloads the small BGE embedding model; later searches use the cached model. No OpenAI calls or OpenAI credits are used, even if a legacy OPENAI_API_KEY remains in the local .env.

## Deploy to Streamlit Community Cloud

1. Push the files in the prepared deployment package to a GitHub branch.
2. Sign in at https://share.streamlit.io and choose Create app.
3. Select the repository and deployment branch; entry point: `UI/app.py`.
4. In Advanced settings, select Python 3.13 and add the following private secrets:

```toml
GROQ_API_KEY = "your-key"
GROQ_MODEL = "openai/gpt-oss-20b"
DEMO_REQUESTS_PER_MINUTE = "4"
```

5. Deploy and test a course question from a separate browser session. The resulting `https://…streamlit.app` URL is the public demo link.

A free Community Cloud app can sleep after inactivity and needs time to wake up. It is a portfolio demo, not an uptime-guaranteed service. Groq's free limits apply to the entire organization, not each visitor; check https://console.groq.com/settings/limits. The application caps requests per server process, question length, context, and generated answer length. Do not enable paid usage without setting provider spend limits.

Alternative: deploy this Dockerfile to a Python/container host. Configure `GROQ_API_KEY` as a server-side secret and use port 8501. This may require a paid hosting plan.

## Privacy and behavior

- Chats live only in each browser's Streamlit session. A full refresh or ended session can clear them; they are not durable account history.
- Archived personal chats, .env files, Windows virtual environments, original PDFs, and old scripts are excluded from the deployment package.
- Relevant course extracts and recent conversation turns are sent to Groq to generate an answer. No API key is sent to the browser.
- References are selected from retrieved passages. LLM answers can still be wrong; check the source excerpts.
- Rate limits are in-memory and per process; use a shared gateway/limiter before scaling to multiple replicas.

## Retrieval changes

The presentation build required a local Ollama BGE-M3 server. This portable copy rebuilds the same course text using BAAI/bge-small-en-v1.5 (384 dimensions), combined with TF-IDF matching. It never mixes the old 1,024-dimensional vectors with the new model. Retrieval behavior can differ from the presentation build. `data/index.json` checks the corpus hash and model identity.

To rebuild after changing the corpus:

```sh
python scripts/build_index.py
```

`export_corpus.py` is only for the trusted original local joblib datasets; it needs the development requirements and those files. The deployed app reads JSON and NumPy, not pickle/joblib.

## Verification

```sh
pip install -r requirements-dev.txt
python -m pytest tests -q
```

Tests cover real retrieval, missing keys, provider quota errors, chat-session isolation, streaming result isolation, lecture mapping, rate limits, and chat controls. Mocked generation tests do not replace a live Groq test with the owner's key.
