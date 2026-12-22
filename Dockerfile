FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PORT=7860 \
    HOME=/home/user \
    PATH="/home/user/.local/bin:${PATH}"

# Create non-root user (required by Hugging Face Spaces, good practice everywhere)
RUN useradd -m -u 1000 user

WORKDIR /app

COPY --chown=user:user requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

COPY --chown=user:user . .

# Ensure SQLite cache directory is writable by non-root user
RUN mkdir -p /app/data && chown -R user:user /app/data

USER user

EXPOSE 7860

HEALTHCHECK CMD python -c "import os, urllib.request; port=os.environ.get('PORT','7860'); urllib.request.urlopen(f'http://127.0.0.1:{port}/_stcore/health', timeout=5)" || exit 1

CMD ["sh", "-c", "exec streamlit run app.py --server.port=${PORT:-7860} --server.address=0.0.0.0 --server.headless=true"]
