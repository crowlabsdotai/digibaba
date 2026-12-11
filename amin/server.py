"""
Smart-glasses backbone — local inference server.

Exactly three models run on THIS laptop, no cloud, no other models or fallbacks:
  - STT: whisper (via faster-whisper)
  - LLM + VLM: qwen3.5:0.8b via Ollama (one model, handles both text and image+text)
  - TTS: MeloTTS (separate Python 3.9 process - see melo_worker.py)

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
from fastapi.responses import StreamingResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
import ollama
import soundfile as sf
import numpy as np

from agent import default_agent

MODEL = "qwen3.5:0.8b"  # LLM + VLM, same model, per requirement. Hangs on this machine's
                         # Ollama MLX runner (confirmed repeatedly) - no fallback model is
                         # used; a hung/failed call surfaces honestly instead of swapping models.

app = FastAPI(title="smart-glasses-backbone")

# ---------------------------------------------------------------------------
# Lazy-loaded heavy models (so the server starts fast; models load on first use)
# ---------------------------------------------------------------------------
_whisper_model = None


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


# Confirmed real gap (found live): faster-whisper's own confidence signals
# (avg_logprob, no_speech_prob) were never read - every transcript got
# trusted equally, so noisy/garbled audio produced a garbled transcript
# that was fed straight to the LLM, which then hallucinated a plausible-
# sounding answer to nonsense instead of saying "didn't catch that."
NO_SPEECH_PROB_THRESHOLD = 0.6   # faster-whisper's own "this was probably not speech" signal
AVG_LOGPROB_THRESHOLD = -1.0     # below this, the model itself was very unsure of the words


def transcribe_with_confidence(path: str) -> tuple[str, bool]:
    """Returns (text, is_confident). is_confident=False means the audio was
    likely noise/unclear speech - caller should NOT pass this to the LLM as
    if it were a real question."""
    model = get_whisper()
    segments, _ = model.transcribe(path, language="en", vad_filter=True)
    segments = list(segments)
    text = " ".join(seg.text.strip() for seg in segments).strip()
    if not segments:
        return text, False
    avg_no_speech = sum(s.no_speech_prob for s in segments) / len(segments)
    avg_logprob = sum(s.avg_logprob for s in segments) / len(segments)
    is_confident = avg_no_speech < NO_SPEECH_PROB_THRESHOLD and avg_logprob > AVG_LOGPROB_THRESHOLD
    return text, is_confident


MELO_URL = "http://127.0.0.1:8788"


def _sanitize_for_tts(text: str) -> str:
    """
    MeloTTS's English G2P module has a confirmed, reproducible crash
    (IndexError, melo/text/english.py) on a bare '#' character - e.g. "#4521"
    makes the whole TTS call 500, which means Ava goes completely SILENT for
    that reply (found live: a driver got no audio at all for "#4521"). The
    model/persona uses "#orderid" naturally, so strip it rather than try to
    prevent every source of it upstream.
    """
    return text.replace("#", "").strip() or "."


def synthesize_speech(text: str) -> tuple[np.ndarray, int]:
    """
    TTS = MeloTTS only, no other backend. Runs as a separate local service
    (melo_worker.py) since it needs Python 3.9 (transformers==4.27.4 pin),
    incompatible with this server's Python 3.12. Raises if the worker isn't
    up - no silent substitution with a different model.
    """
    import urllib.request
    import urllib.parse
    text = _sanitize_for_tts(text)
    body = urllib.parse.urlencode({"text": text}).encode()
    req = urllib.request.Request(f"{MELO_URL}/tts", data=body, method="POST")
    with urllib.request.urlopen(req, timeout=20) as resp:
        wav_bytes = resp.read()
    samples, sr = sf.read(io.BytesIO(wav_bytes), dtype="float32")
    return samples, sr


FILLER_PHRASES = [
    "One moment, checking that for you.",
    "Hold on, let me look that up.",
    "Just a second, confirming now.",
    "Give me a moment, I'm on it.",
    "Hang on, my brain's running on laundry time today.",
    "One sec - slower than usual, but I'm on it.",
    "Give me a beat, almost there.",
    "Hold up, let me catch up with you.",
    "Just a moment - good things take a sec.",
    "Okay, give me one more second here.",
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
    demo eats whisper's ~2.5s load + MeloTTS's load + Ollama's ~10s cold model
    load, all stacked into one laggy first interaction.
    """
    print("[server] preloading STT (whisper) ...")
    get_whisper()
    print("[server] preloading TTS (MeloTTS - will raise clearly if its worker isn't running) ...")
    synthesize_speech("ready")
    print("[server] generating filler clips ...")
    generate_fillers()
    print("[server] warming up LLM (ollama) and pinning it in memory ...")
    try:
        import concurrent.futures
        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as ex:
            future = ex.submit(
                ollama.chat,
                model=MODEL,
                messages=[{"role": "user", "content": "hi"}],
                keep_alive="30m",  # keep resident; Ollama's default unload-after-5min
                think=False,  # root-cause fix: thinking mode caused 38-180s+ hangs, confirmed
            )  # causes a ~10s reload on the next call otherwise
            future.result(timeout=20)  # don't let a hung model block server startup
        print("[server] LLM warm.")
    except concurrent.futures.TimeoutError:
        print(f"[server] LLM warmup timed out after 20s (model may be hung) - server starting anyway, calls will time out honestly per-request")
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
        text, is_confident = transcribe_with_confidence(path)
    finally:
        os.unlink(path)
    return {"text": text, "confident": is_confident, "ms": int((time.time() - t0) * 1000)}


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
        heard, is_confident = transcribe_with_confidence(path)
    finally:
        os.unlink(path)

    if not heard or not is_confident:
        # Confirmed real bug: unclear/noisy audio produced a garbled
        # transcript that got fed to the LLM, which then hallucinated a
        # plausible-sounding answer to nonsense. Say so instead of guessing.
        heard = heard or "..."
        reply = "Sorry, I didn't catch that clearly - can you say it again?"
    else:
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
        heard, _is_confident = transcribe_with_confidence(path)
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
