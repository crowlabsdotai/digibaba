# Main Ava prototype server: FastAPI + faster-whisper + Kokoro (fallback TTS).
# Ollama is NOT in this image; it runs natively on the Mac (Metal GPU) and is
# reached via OLLAMA_HOST. MeloTTS runs in its own container (Dockerfile.melo).
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    HF_HUB_DISABLE_XET=1

# espeak-ng: Kokoro phonemizer
RUN apt-get update \
 && apt-get install -y --no-install-recommends espeak-ng curl \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
# CPU-only torch wheels (Kokoro pulls torch; avoid multi-GB CUDA builds)
RUN pip install --extra-index-url https://download.pytorch.org/whl/cpu -r requirements.txt \
 && python -m spacy download en_core_web_sm

COPY agent.py server.py ./
COPY static ./static

EXPOSE 8787
HEALTHCHECK --interval=15s --timeout=5s --start-period=120s --retries=5 \
  CMD curl -fsS http://localhost:8787/health || exit 1
CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "8787"]
