# Hugging Face Spaces (Docker SDK) or any container host. The first start downloads open data and trains (~3 min).
FROM python:3.13-slim
RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*
RUN useradd -m app
WORKDIR /home/app/spectraiq
COPY --chown=app requirements.txt .
COPY --chown=app requirements-dev.txt .
RUN pip install --no-cache-dir -r requirements.txt -r requirements-dev.txt
COPY --chown=app . .
USER app
# Build at image-build time so visitors never wait for training.
RUN python -m spectraiq.train && python -m pytest -q
EXPOSE 7860
# XSRF protection is off because Hugging Face serves the app inside an iframe, where it blocks file uploads.
CMD ["streamlit", "run", "app.py", "--server.port=7860", "--server.address=0.0.0.0", "--server.headless=true", "--browser.gatherUsageStats=false", "--server.enableXsrfProtection=false"]
