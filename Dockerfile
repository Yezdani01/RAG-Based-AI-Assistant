FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY UI/admin_dashboard.py UI/visitor_storage.py UI/visitor_identity.py UI/starters.py UI/app.py UI/process_incoming.py UI/chat_storage.py ./UI/
COPY data ./data
COPY .streamlit/config.toml ./.streamlit/config.toml
RUN useradd --create-home appuser && chown -R appuser:appuser /app
USER appuser
EXPOSE 8501
HEALTHCHECK CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8501/_stcore/health')"
CMD ["python", "-m", "streamlit", "run", "UI/app.py", "--server.address=0.0.0.0", "--server.port=8501"]
