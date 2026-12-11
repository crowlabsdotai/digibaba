#!/usr/bin/env python3
"""
Live, hands-free conversation loop through your headset — no push-to-talk.

Continuously listens via ffmpeg (avfoundation) -> raw PCM stream, detects
speech start/stop with simple energy-based VAD (auto-calibrates to room
noise for ~1s on startup), and on each utterance: sends it to the local
/voice endpoint (STT -> LLM harness -> TTS) and plays the spoken reply
through your headset, then keeps listening.

Usage:
    source venv/bin/activate
    python3 live.py
Ctrl+C to stop.
"""
import subprocess
import sys
import time
import io
import os
import glob
import random
import threading
import concurrent.futures
import base64
import select
import urllib.request

import numpy as np
import soundfile as sf
import noisereduce as nr

NOISE_PROFILE = None  # set from the real room noise sample at calibration time

SERVER = "http://localhost:8787"
FILLER_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "fillers")
FILLER_MIN_WAIT_S = 2.0  # only bother with a filler if the LLM call might outlast one
MIC_DEVICE = ":1"  # "External Microphone" per `ffmpeg -f avfoundation -list_devices true -i ""`
SAMPLE_RATE = 16000
FRAME_MS = 30
FRAME_SAMPLES = SAMPLE_RATE * FRAME_MS // 1000  # samples per frame
SILENCE_HANGOVER_S = 1.0   # how much trailing silence ends an utterance
MIN_UTTERANCE_S = 0.2      # ignore shorter blips (coughs, clicks)
MAX_UTTERANCE_S = 15.0     # safety cap
CALIBRATION_S = 1.0        # initial seconds used to measure ambient noise floor
SPEECH_MULTIPLIER = 1.6    # speech threshold = noise floor * this (lowered: 2.5x was
                           # too strict when the room noise floor is itself loud/variable
                           # -e.g. 765.5 one run vs ~350-400 another- causing real speech
                           # to flicker in/out of threshold and get discarded as "too short")


def start_mic_stream():
    cmd = [
        "ffmpeg", "-f", "avfoundation", "-i", MIC_DEVICE,
        "-ar", str(SAMPLE_RATE), "-ac", "1", "-f", "s16le", "-loglevel", "error", "-",
    ]
    return subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=FRAME_SAMPLES * 2)


def rms(frame: np.ndarray) -> float:
    if len(frame) == 0:
        return 0.0
    return float(np.sqrt(np.mean(frame.astype(np.float64) ** 2)))


def _post_file(path: str, field_name: str, filename: str, content_type: str, data: bytes):
    boundary = "----localhackboundary"
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="{field_name}"; filename="{filename}"\r\n'
        f"Content-Type: {content_type}\r\n\r\n"
    ).encode() + data + f"\r\n--{boundary}--\r\n".encode()
    req = urllib.request.Request(
        f"{SERVER}{path}", data=body, method="POST",
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read(), dict(resp.headers.items())


def _post_form(path: str, fields: dict):
    boundary = "----localhackboundary"
    body = b""
    for key, value in fields.items():
        body += (
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"{key}\"\r\n\r\n{value}\r\n"
        ).encode()
    body += f"--{boundary}--\r\n".encode()
    req = urllib.request.Request(
        f"{SERVER}{path}", data=body, method="POST",
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read(), dict(resp.headers.items())


def drain_stale_audio(proc):
    """
    Wilson (crowlabsdotai/Wilson) guards playback with an is_playing_tts flag
    so wake/sleep detection and transcription don't fire on stale or
    self-generated audio while a reply is speaking. We don't have a separate
    audio-reading thread (afplay blocks the whole main loop already, so
    nothing processes frames WHILE playing) - but ffmpeg keeps writing mic
    PCM to its pipe in the background during that block regardless, so by
    the time afplay returns, the pipe holds several seconds of BACKLOGGED,
    stale audio (which may include mic bleed of the agent's own voice).
    Without this, that backlog gets processed as if it just happened the
    moment we resume reading. Drain it first.
    """
    drained_bytes = 0
    while True:
        ready, _, _ = select.select([proc.stdout], [], [], 0)  # non-blocking check
        if not ready:
            break
        chunk = proc.stdout.read(FRAME_SAMPLES * 2)
        if not chunk:
            break
        drained_bytes += len(chunk)
    if drained_bytes:
        print(f"[live] drained {drained_bytes} bytes of stale audio buffered during playback")


def play_random_filler():
    """Play a short 'hmm, let me check' style clip - like Wilson's asset/audios/gaps/,
    but generated locally with our own TTS voice (see server.py's generate_fillers())."""
    clips = glob.glob(os.path.join(FILLER_DIR, "*.wav"))
    if not clips:
        return
    subprocess.run(["afplay", random.choice(clips)])


def split_sentences(text: str) -> list[str]:
    """Split on sentence boundaries, keeping the punctuation. Simple regex -
    good enough for TTS pacing, not meant to be linguistically perfect."""
    import re
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return [p for p in parts if p]


def send_utterance(pcm_int16: np.ndarray):
    audio_float = pcm_int16.astype(np.float32) / 32768.0

    # Spectral-gating noise reduction (crowded-venue use case) using the real
    # room noise sample captured at calibration time - same library Wilson
    # (crowlabsdotai/Wilson) lists as a dependency for this exact purpose.
    if NOISE_PROFILE is not None and len(NOISE_PROFILE) > 0:
        try:
            audio_float = nr.reduce_noise(y=audio_float, sr=SAMPLE_RATE, y_noise=NOISE_PROFILE)
        except Exception as e:
            print(f"  [noise reduction skipped: {e}]")

    buf = io.BytesIO()
    sf.write(buf, audio_float, SAMPLE_RATE, format="WAV")
    wav_bytes = buf.getvalue()

    t0 = time.time()
    # Step 1: STT alone - this is fast (~0.4-0.6s measured), so no filler needed here.
    stt_resp, _ = _post_file("/stt", "audio", "utt.wav", "audio/wav", wav_bytes)
    import json
    stt_data = json.loads(stt_resp)
    heard = stt_data.get("text", "").strip() or "..."
    is_confident = stt_data.get("confident", True)
    print(f"  you said: {heard}" + ("" if is_confident else "  [low confidence - likely noise/cross-talk]"))

    if not is_confident:
        # Confirmed real bug: server.py's /voice endpoint had this gate, but
        # live.py calls /stt + /chat directly (for the filler-overlap logic)
        # and never checked the confidence field it was already getting back
        # - so unclear audio (ambient chatter, not the driver) still got
        # treated as a real question and produced a hallucinated answer.
        reply = "Didn't catch that clearly - go ahead and say it again."
        print(f"  agent:    {reply}")
        speak_reply(reply)
        return

    # Step 2: LLM call in a background thread (this is the slow, variable part).
    # If it's not done within FILLER_MIN_WAIT_S, play a filler clip to cover
    # the gap instead of leaving dead air, then keep waiting.
    result = {}

    def worker():
        try:
            chat_body, _ = _post_form("/chat", {"message": heard})
            result["reply"] = json.loads(chat_body).get("text", "")
        except Exception as e:
            result["error"] = str(e)

    thread = threading.Thread(target=worker)
    thread.start()
    thread.join(timeout=FILLER_MIN_WAIT_S)

    if thread.is_alive():
        print("  (taking a moment - playing filler)")
        play_random_filler()
        thread.join()

    ms = int((time.time() - t0) * 1000)
    if "error" in result:
        print(f"  agent:    [error: {result['error']}]")
        return
    reply = result.get("reply", "")
    print(f"  agent:    {reply}")
    print(f"  latency (to text):  {ms}ms")

    # Step 3: sentence-pipelined TTS. Play sentence 1 the moment it's ready
    # instead of waiting for the whole reply to synthesize, and synthesize
    # sentence N+1 WHILE sentence N is still playing (overlapped, not
    # sequential) - this is what actually makes a multi-sentence reply feel
    # fast, since MeloTTS's per-call synthesis time can't be reduced further
    # (tested: GPU/MPS fails outright on this model, CPU thread count has no
    # effect, text length isn't a clean predictor of synthesis time either).
    speak_reply(reply)


def synthesize_sentence(text: str) -> bytes | None:
    try:
        body, _ = _post_form("/tts", {"text": text})
        return body
    except Exception as e:
        print(f"  [tts error on sentence: {e}]")
        return None


def speak_reply(reply: str):
    """Sentence-pipelined TTS playback: play sentence 1 the moment it's ready
    instead of waiting for the whole reply to synthesize, and synthesize
    sentence N+1 WHILE sentence N is still playing (overlapped, not
    sequential) - this is what actually makes a multi-sentence reply feel
    fast, since MeloTTS's per-call synthesis time can't be reduced further
    (tested: GPU/MPS fails outright on this model, CPU thread count has no
    effect, text length isn't a clean predictor of synthesis time either).
    Shared by both live replies and the startup greeting."""
    sentences = split_sentences(reply) or [reply]
    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as tts_pool:
        next_future = tts_pool.submit(synthesize_sentence, sentences[0])
        for i, sentence in enumerate(sentences):
            audio_bytes = next_future.result()
            # Kick off the NEXT sentence's synthesis now, before playing this
            # one, so it's ready (or closer to ready) by the time this finishes.
            if i + 1 < len(sentences):
                next_future = tts_pool.submit(synthesize_sentence, sentences[i + 1])
            if audio_bytes:
                path = f"/tmp/live_reply_{i}.wav"
                with open(path, "wb") as f:
                    f.write(audio_bytes)
                subprocess.run(["afplay", path])


def main():
    print(f"[live] starting mic stream on device {MIC_DEVICE} ...")
    proc = start_mic_stream()

    print(f"[live] calibrating noise floor for {CALIBRATION_S}s — stay quiet...")
    noise_frames = []
    noise_profile_frames = []  # raw frames kept as a real noise sample for noisereduce
    calib_frames_needed = int(CALIBRATION_S * 1000 / FRAME_MS)
    for _ in range(calib_frames_needed):
        raw = proc.stdout.read(FRAME_SAMPLES * 2)
        if not raw:
            break
        frame = np.frombuffer(raw, dtype=np.int16)
        noise_frames.append(rms(frame))
        noise_profile_frames.append(frame)
    noise_floor = max(np.mean(noise_frames) if noise_frames else 50.0, 20.0)
    threshold = noise_floor * SPEECH_MULTIPLIER
    global NOISE_PROFILE
    NOISE_PROFILE = (
        np.concatenate(noise_profile_frames).astype(np.float32) / 32768.0
        if noise_profile_frames else None
    )
    print(f"[live] noise floor={noise_floor:.1f}, speech threshold={threshold:.1f}")
    print("[live] listening... just talk naturally. Ctrl+C to stop.")

    # Startup greeting (mirrors Wilson's asset/audios/starters/ - a greeting
    # played on wake) - generated through the real pipeline, not a canned
    # clip, so it uses the actual persona and reflects whether the agent is
    # actually reachable before you start talking to it.
    try:
        # "what's today" hits the deterministic route-summary fast path in
        # agent.py - the real seeded route, not a generic LLM greeting that
        # could hallucinate. This is the actual "driver opens the app" moment.
        greet_body, _ = _post_form("/chat", {"message": "what's today"})
        import json as _json
        greeting = _json.loads(greet_body).get("text", "")
        if greeting:
            print(f"[live] agent: {greeting}")
            speak_reply(greeting)
    except Exception as e:
        print(f"[live] startup greeting failed ({e}) - continuing anyway")

    buffer = []
    in_speech = False
    silence_run = 0.0
    speech_duration = 0.0

    try:
        while True:
            raw = proc.stdout.read(FRAME_SAMPLES * 2)
            if not raw:
                print("[live] mic stream ended unexpectedly, restarting...")
                proc = start_mic_stream()
                continue
            frame = np.frombuffer(raw, dtype=np.int16)
            level = rms(frame)
            is_loud = level > threshold

            if is_loud:
                if not in_speech:
                    print("[live] 🎙 speech detected...")
                in_speech = True
                silence_run = 0.0
                speech_duration += FRAME_MS / 1000
                buffer.append(frame)
            elif in_speech:
                silence_run += FRAME_MS / 1000
                buffer.append(frame)  # keep trailing silence briefly, natural-sounding cutoff
                if silence_run >= SILENCE_HANGOVER_S or speech_duration >= MAX_UTTERANCE_S:
                    if speech_duration >= MIN_UTTERANCE_S:
                        print("[live] 🤖 processing...")
                        full = np.concatenate(buffer)
                        send_utterance(full)
                        drain_stale_audio(proc)
                        print("[live] listening...")
                    else:
                        # Previously this discarded silently - looked like the system was
                        # just ignoring you with no explanation. Now it says so.
                        print(f"[live] (too short, {speech_duration:.2f}s - ignored, keep talking)")
                    buffer = []
                    in_speech = False
                    silence_run = 0.0
                    speech_duration = 0.0
    except KeyboardInterrupt:
        print("\n[live] stopping.")
    finally:
        proc.terminate()


if __name__ == "__main__":
    main()
