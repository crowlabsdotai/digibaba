"""Ava API fixtures for UI development."""
import base64
import os
import random
import subprocess
import time

from fastapi import FastAPI, File, Form, Response, UploadFile
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Ava UI Mock")
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "*").split(","),
    allow_methods=["GET", "POST"],
    expose_headers=["X-Heard", "X-Reply", "X-Ms"],
)

TRANSCRIPTS = ("Where should I go next?", "Is there a café nearby?", "What am I looking at?")
REPLIES = (
    "This is a demo reply. Let's head toward the park.",
    "This is a demo reply. Imagine a café just around the corner.",
    "This is a demo reply. We could take the scenic route.",
)


def text_reply(text: str):
    return {"text": text, "ms": random.randint(20, 200)}


def speech(text: str, heard: str | None = None):
    started = time.monotonic()
    wav = subprocess.run(
        ["espeak-ng", "--stdout", "--stdin"],
        input=text.encode(), capture_output=True, check=True, timeout=10,
    ).stdout
    # eSpeak writes streaming lengths to stdout. Set the actual WAV sizes so
    # browser audio players can calculate duration and seek.
    if wav[36:40] == b"data":
        wav = wav[:4] + (len(wav) - 8).to_bytes(4, "little") + wav[8:40] + (len(wav) - 44).to_bytes(4, "little") + wav[44:]
    headers = {}
    if heard is not None:
        headers = {
            "X-Heard": base64.b64encode(heard.encode()).decode(),
            "X-Reply": base64.b64encode(text.encode()).decode(),
            "X-Ms": str(int((time.monotonic() - started) * 1000)),
        }
    return Response(wav, media_type="audio/wav", headers=headers)


@app.get("/health")
def health():
    return {"ok": True, "model": "ava-ui-mock", "time": time.time()}


@app.post("/stt")
def stt(audio: UploadFile = File(...)):
    return text_reply(random.choice(TRANSCRIPTS))


@app.post("/chat")
def chat(message: str = Form(...)):
    return text_reply(random.choice(REPLIES))


@app.post("/reset")
def reset():
    return {"ok": True}


@app.post("/vision")
def vision(image: UploadFile = File(...), question: str = Form("What do you see?")):
    return text_reply(random.choice(REPLIES))


@app.post("/tts")
def tts(text: str = Form(...)):
    return speech(text[:500])


@app.post("/voice")
def voice(audio: UploadFile = File(...)):
    return speech(random.choice(REPLIES), random.choice(TRANSCRIPTS))


@app.post("/see")
def see(image: UploadFile = File(...), audio: UploadFile = File(...)):
    return speech(random.choice(REPLIES), random.choice(TRANSCRIPTS))
