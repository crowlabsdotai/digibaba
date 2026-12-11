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
import base64
import urllib.request

import numpy as np
import soundfile as sf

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


def play_random_filler():
    """Play a short 'hmm, let me check' style clip - like Wilson's asset/audios/gaps/,
    but generated locally with our own TTS voice (see server.py's generate_fillers())."""
    clips = glob.glob(os.path.join(FILLER_DIR, "*.wav"))
    if not clips:
        return
    subprocess.run(["afplay", random.choice(clips)])


def send_utterance(pcm_int16: np.ndarray):
    buf = io.BytesIO()
    sf.write(buf, pcm_int16.astype(np.float32) / 32768.0, SAMPLE_RATE, format="WAV")
    wav_bytes = buf.getvalue()

    t0 = time.time()
    # Step 1: STT alone - this is fast (~0.4-0.6s measured), so no filler needed here.
    stt_resp, _ = _post_file("/stt", "audio", "utt.wav", "audio/wav", wav_bytes)
    import json
    heard = json.loads(stt_resp).get("text", "").strip() or "..."
    print(f"  you said: {heard}")

    # Step 2: LLM + TTS run in a background thread (this is the slow, variable part -
    # we measured anywhere from ~2s to ~10s). If it's not done within FILLER_MIN_WAIT_S,
    # play a filler clip to cover the gap instead of leaving dead air, then keep waiting.
    result = {}

    def worker():
        try:
            chat_body, _ = _post_form("/chat", {"message": heard})
            result["reply"] = json.loads(chat_body).get("text", "")
            tts_body, _ = _post_form("/tts", {"text": result["reply"]})
            result["audio"] = tts_body
        except Exception as e:
            result["error"] = str(e)

    thread = threading.Thread(target=worker)
    thread.start()
    thread.join(timeout=FILLER_MIN_WAIT_S)

    if thread.is_alive():
        print("  (taking a moment - playing filler)")
        play_random_filler()
        thread.join()  # wait for the real reply, now that the gap is covered

    ms = int((time.time() - t0) * 1000)
    if "error" in result:
        print(f"  agent:    [error: {result['error']}]")
        return
    reply = result.get("reply", "")
    print(f"  agent:    {reply}")
    print(f"  latency:  {ms}ms")

    out_path = "/tmp/live_reply.wav"
    with open(out_path, "wb") as f:
        f.write(result.get("audio", b""))
    subprocess.run(["afplay", out_path])


def main():
    print(f"[live] starting mic stream on device {MIC_DEVICE} ...")
    proc = start_mic_stream()

    print(f"[live] calibrating noise floor for {CALIBRATION_S}s — stay quiet...")
    noise_frames = []
    calib_frames_needed = int(CALIBRATION_S * 1000 / FRAME_MS)
    for _ in range(calib_frames_needed):
        raw = proc.stdout.read(FRAME_SAMPLES * 2)
        if not raw:
            break
        frame = np.frombuffer(raw, dtype=np.int16)
        noise_frames.append(rms(frame))
    noise_floor = max(np.mean(noise_frames) if noise_frames else 50.0, 20.0)
    threshold = noise_floor * SPEECH_MULTIPLIER
    print(f"[live] noise floor={noise_floor:.1f}, speech threshold={threshold:.1f}")
    print("[live] listening... just talk naturally. Ctrl+C to stop.")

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
