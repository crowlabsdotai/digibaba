"""
Smart-glasses backbone — local inference server.

All four models run on THIS laptop, no cloud:
  - LLM + VLM: qwen3.5:0.8b via Ollama (one model, handles both text and image+text)
  - STT: faster-whisper (tiny.en / base.en)
  - TTS: Kokoro-82M

The phone (standing in for smart-glasses: camera + mic + speaker) talks to this
server over the local WiFi network. No internet needed for inference once models
are pulled/downloaded once.

Run:
    source venv/bin/activate
    uvicorn server:app --host 0.0.0.0 --port 8787
Then on the phone (same WiFi), open http://<this-laptop's-LAN-IP>:8787
"""
import io
import time
import base64
import tempfile
import os

# This venue's WiFi stalls forever on HuggingFace's new Xet CDN (confirmed:
# 0 bytes transferred for 7+ minutes on cas-server.xethub.hf.co) but works
# fine on classic HTTP downloads. Force classic HTTP for any model fetch.
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")

from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
import ollama
import soundfile as sf
import numpy as np

from agent import default_agent

MODEL = "llama3.2:3b"  # LLM only — qwen3.5:0.8b's MLX runner hangs on this machine (confirmed bug, not RAM)

app = FastAPI(title="smart-glasses-backbone")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in os.environ.get(
        "CORS_ORIGINS",
        "http://localhost:1420,http://127.0.0.1:1420,tauri://localhost,http://tauri.localhost,https://tauri.localhost",
    ).split(",") if origin.strip()],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
    expose_headers=["X-Heard", "X-Reply", "X-Ms"],
)

# ---------------------------------------------------------------------------
# Lazy-loaded heavy models (so the server starts fast; models load on first use)
# ---------------------------------------------------------------------------
_whisper_model = None
_kokoro_pipeline = None


def get_whisper():
    global _whisper_model
    if _whisper_model is None:
        from faster_whisper import WhisperModel
        # "tiny" (multilingual) is already fully cached on this machine from a
        # prior project; base.en's download stalled on venue WiFi. Forcing
        # language="en" below gets English-only behavior out of it.
        print("[server] loading faster-whisper tiny (cached, forced to English) ...")
        _whisper_model = WhisperModel("tiny", device="cpu", compute_type="int8")
    return _whisper_model


_kokoro_failed = False


def _kokoro_weights_ready() -> bool:
    """
    Check on disk whether Kokoro's weights finished downloading, WITHOUT
    touching the network or the kokoro library. Venue WiFi stalls (not
    errors) on large downloads, and a stall never raises an exception -
    it just hangs forever - so we must never let a call path reach a
    lazy-download unless we already know the file is complete.
    """
    import glob
    cache_dir = os.path.expanduser("~/.cache/huggingface/hub/models--hexgrad--Kokoro-82M/blobs")
    if not os.path.isdir(cache_dir):
        return False
    if glob.glob(os.path.join(cache_dir, "*.incomplete")):
        return False  # a download is in progress or stalled
    # the main weight blob is ~327MB; anything that large and non-.incomplete counts as done
    for name in os.listdir(cache_dir):
        p = os.path.join(cache_dir, name)
        if not name.endswith(".incomplete") and os.path.isfile(p) and os.path.getsize(p) > 100_000_000:
            return True
    return False


def get_kokoro():
    global _kokoro_pipeline, _kokoro_failed
    if _kokoro_pipeline is None and not _kokoro_failed:
        from kokoro import KPipeline
        print("[server] loading Kokoro TTS ...")
        _kokoro_pipeline = KPipeline(lang_code="a")  # 'a' = American English
    return _kokoro_pipeline


MELO_URL = "http://127.0.0.1:8788"
_melo_down = False


def _melo_speak(text: str):
    """Call the MeloTTS worker (separate Python 3.9 process - see melo_worker.py
    and melo_worker_README in comments above). Returns (samples, sample_rate)
    or raises if the worker isn't up."""
    import urllib.request
    import urllib.parse
    body = urllib.parse.urlencode({"text": text}).encode()
    req = urllib.request.Request(f"{MELO_URL}/tts", data=body, method="POST")
    with urllib.request.urlopen(req, timeout=20) as resp:
        wav_bytes = resp.read()
    samples, sr = sf.read(io.BytesIO(wav_bytes), dtype="float32")
    return samples, sr


def synthesize_speech(text: str) -> tuple[np.ndarray, int]:
    """
    TTS with automatic fallbacks, tried in order:
      1. MeloTTS (best quality) - runs as a separate local service (melo_worker.py)
         since it needs Python 3.9 (transformers==4.27.4 pin), incompatible with
         this server's Python 3.12.
      2. Kokoro, if its weights finished downloading.
      3. macOS's built-in `say` (zero-download, always available) as the final
         fallback so the demo never blocks.
    Returns (samples, sample_rate) - the three backends differ (24000/22050/varies).
    """
    global _kokoro_failed, _melo_down
    if not _melo_down:
        try:
            return _melo_speak(text)
        except Exception as e:
            print(f"[tts] MeloTTS worker unavailable ({e}), falling back to Kokoro/say")
            _melo_down = True

    if not _kokoro_failed and not _kokoro_weights_ready():
        print("[tts] Kokoro weights still downloading (not touching network) -> macOS `say` for now")
        _kokoro_failed = True  # re-checked lazily is unnecessary; a later manual restart will pick it up
    if not _kokoro_failed:
        try:
            pipeline = get_kokoro()
            chunks = [audio for _, _, audio in pipeline(text, voice="af_heart")]
            full = np.concatenate(chunks) if chunks else np.zeros(1, dtype=np.float32)
            return full, 24000
        except Exception as e:
            print(f"[tts] Kokoro unavailable ({e}), falling back to macOS `say`")
            _kokoro_failed = True

    # Fallback: macOS `say` -> aiff -> read back as float32 samples
    with tempfile.NamedTemporaryFile(suffix=".aiff", delete=False) as f:
        aiff_path = f.name
    try:
        safe_text = text.replace('"', "'")
        os.system(f'say -v Samantha -o "{aiff_path}" "{safe_text}"')
        data, sr = sf.read(aiff_path, dtype="float32")
        return data, sr
    finally:
        os.unlink(aiff_path)


FILLER_PHRASES = [
    "One moment, checking that for you.",
    "Hold on, let me look that up.",
    "Just a second, confirming now.",
    "Give me a moment, I'm on it.",
]
FILLER_DIR = "static/fillers"


def generate_fillers():
    """
    Pre-generate a few short 'still working on it' lines, like Wilson's
    asset/audios/gaps/ clips - played by the phone the instant it sends a
    request, swapped for the real reply once it arrives, so a 2-10s LLM
    call doesn't feel like dead air. Generated locally with our own TTS
    backend (not downloaded) so the voice matches the assistant's actual
    voice instead of a stranger's.
    """
    os.makedirs(FILLER_DIR, exist_ok=True)
    for i, phrase in enumerate(FILLER_PHRASES):
        path = os.path.join(FILLER_DIR, f"filler_{i}.wav")
        if os.path.exists(path):
            continue
        samples, sr = synthesize_speech(phrase)
        sf.write(path, samples, sr)
    print(f"[server] {len(FILLER_PHRASES)} filler clips ready in {FILLER_DIR}/")


@app.on_event("startup")
def preload_models():
    """
    Load every model once at server startup, not on the first phone request.
    Without this, whoever triggers the first /voice or /see call during the
    demo eats whisper's ~2.5s load + kokoro's load + Ollama's ~10s cold model
    load, all stacked into one laggy first interaction.
    """
    print("[server] preloading STT (whisper) ...")
    get_whisper()
    print("[server] preloading TTS (kokoro, falls back to macOS `say` if not ready) ...")
    synthesize_speech("ready")
    print("[server] generating filler clips ...")
    generate_fillers()
    print("[server] warming up LLM (ollama) and pinning it in memory ...")
    try:
        ollama.chat(
            model=MODEL,
            messages=[{"role": "user", "content": "hi"}],
            keep_alive="30m",  # keep resident; Ollama's default unload-after-5min
        )  # causes a ~10s reload on the next call otherwise
        print("[server] LLM warm.")
    except Exception as e:
        print(f"[server] LLM warmup failed (will retry lazily on first request): {e}")
    print("[server] all models preloaded, ready.")


# ---------------------------------------------------------------------------
# Health
# ---------------------------------------------------------------------------
@app.get("/health")
def health():
    return {"ok": True, "model": MODEL, "time": time.time()}


# ---------------------------------------------------------------------------
# STT: audio in -> text out
# ---------------------------------------------------------------------------
@app.post("/stt")
def stt(audio: UploadFile = File(...)):
    t0 = time.time()
    raw = audio.file.read()
    suffix = os.path.splitext(audio.filename or "audio.webm")[1] or ".webm"
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as f:
        f.write(raw)
        path = f.name
    try:
        model = get_whisper()
        segments, info = model.transcribe(path, language="en", vad_filter=True)
        text = " ".join(seg.text.strip() for seg in segments).strip()
    finally:
        os.unlink(path)
    return {"text": text, "ms": int((time.time() - t0) * 1000)}


# ---------------------------------------------------------------------------
# Chat (LLM): text in -> text out
# ---------------------------------------------------------------------------
@app.post("/chat")
def chat(message: str = Form(...)):
    result = default_agent.say(message)
    return {"text": result["reply"], "ms": result["ms"]}


@app.post("/reset")
def reset():
    default_agent.reset()
    return {"ok": True}


# ---------------------------------------------------------------------------
# Vision (VLM): image (+ optional question) in -> text out
# ---------------------------------------------------------------------------
@app.post("/vision")
def vision(image: UploadFile = File(...), question: str = Form("What do you see?")):
    img_bytes = image.file.read()
    result = default_agent.see(question, img_bytes)
    return {"text": result["reply"], "ms": result["ms"]}


# ---------------------------------------------------------------------------
# TTS: text in -> wav audio out
# ---------------------------------------------------------------------------
@app.post("/tts")
def tts(text: str = Form(...)):
    t0 = time.time()
    full, sr = synthesize_speech(text)

    buf = io.BytesIO()
    sf.write(buf, full, sr, format="WAV")
    buf.seek(0)
    print(f"[tts] {int((time.time()-t0)*1000)}ms for {len(text)} chars")
    return StreamingResponse(buf, media_type="audio/wav")


# ---------------------------------------------------------------------------
# Combined pipeline: audio in -> (STT -> LLM) -> spoken reply out
# Mirrors the "glasses" use case: you talk, it understands, it answers aloud.
# ---------------------------------------------------------------------------
@app.post("/voice")
def voice(audio: UploadFile = File(...)):
    t0 = time.time()
    raw = audio.file.read()
    suffix = os.path.splitext(audio.filename or "audio.webm")[1] or ".webm"
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as f:
        f.write(raw)
        path = f.name
    try:
        whisper = get_whisper()
        segments, _ = whisper.transcribe(path, language="en", vad_filter=True)
        heard = " ".join(seg.text.strip() for seg in segments).strip()
    finally:
        os.unlink(path)

    if not heard:
        heard = "..."

    result = default_agent.say(heard)
    reply = result["reply"]

    full, sr = synthesize_speech(reply)

    buf = io.BytesIO()
    sf.write(buf, full, sr, format="WAV")
    buf.seek(0)
    ms = int((time.time() - t0) * 1000)
    print(f"[voice] heard={heard!r} reply={reply!r} total={ms}ms")

    # Return text alongside audio via header (base64, since StreamingResponse body is the wav)
    headers = {
        "X-Heard": base64.b64encode(heard.encode()).decode(),
        "X-Reply": base64.b64encode(reply.encode()).decode(),
        "X-Ms": str(ms),
    }
    return StreamingResponse(buf, media_type="audio/wav", headers=headers)


# ---------------------------------------------------------------------------
# Combined pipeline: image + spoken question -> (STT -> VLM) -> spoken reply
# This is the actual "smart glasses" moment: look at something, ask about it.
# ---------------------------------------------------------------------------
@app.post("/see")
def see(image: UploadFile = File(...), audio: UploadFile = File(...)):
    t0 = time.time()
    img_bytes = image.file.read()

    raw = audio.file.read()
    suffix = os.path.splitext(audio.filename or "audio.webm")[1] or ".webm"
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as f:
        f.write(raw)
        path = f.name
    try:
        whisper = get_whisper()
        segments, _ = whisper.transcribe(path, language="en", vad_filter=True)
        heard = " ".join(seg.text.strip() for seg in segments).strip()
    finally:
        os.unlink(path)

    question = heard if heard else "What do you see? Describe it briefly."

    result = default_agent.see(question, img_bytes)
    reply = result["reply"]

    full, sr = synthesize_speech(reply)

    buf = io.BytesIO()
    sf.write(buf, full, sr, format="WAV")
    buf.seek(0)
    ms = int((time.time() - t0) * 1000)
    print(f"[see] question={question!r} reply={reply!r} total={ms}ms")

    headers = {
        "X-Heard": base64.b64encode(question.encode()).decode(),
        "X-Reply": base64.b64encode(reply.encode()).decode(),
        "X-Ms": str(ms),
    }
    return StreamingResponse(buf, media_type="audio/wav", headers=headers)


app.mount("/", StaticFiles(directory="static", html=True), name="static")
