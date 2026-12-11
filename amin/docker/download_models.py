"""
Boot step: download every model the Ava voice server needs into the shared
mount (./models), so the server and MeloTTS containers can run fully offline.
Runs once in the `boot` service; re-running only fetches what's missing.
"""
import nltk
from huggingface_hub import snapshot_download

HF_REPOS = [
    # faster-whisper "tiny" (STT, server.py)
    ("Systran/faster-whisper-tiny", None),
    # Kokoro TTS fallback (server.py); only the weights + voice it uses
    ("hexgrad/Kokoro-82M", ["config.json", "kokoro-v1_0.pth", "voices/af_heart.pt"]),
    # MeloTTS English voice (melo_worker.py)
    ("myshell-ai/MeloTTS-English", None),
    # BERT used by MeloTTS's English text frontend
    ("bert-base-uncased", ["*.json", "*.txt", "pytorch_model.bin"]),
]

NLTK_PACKAGES = ["averaged_perceptron_tagger", "averaged_perceptron_tagger_eng", "cmudict"]

for repo, patterns in HF_REPOS:
    print(f"[boot] {repo} ...", flush=True)
    snapshot_download(repo, allow_patterns=patterns)

for pkg in NLTK_PACKAGES:
    print(f"[boot] nltk {pkg} ...", flush=True)
    nltk.download(pkg, quiet=True)

print("[boot] all models ready.", flush=True)
