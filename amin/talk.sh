#!/bin/bash
# Push-to-talk test: records N seconds from your headset mic, sends it through
# the full local voice pipeline (STT -> LLM harness -> TTS), plays the reply
# back through your headset speaker.
#
# Usage: ./talk.sh [seconds]   (default 5)

SECONDS_TO_RECORD="${1:-5}"
SERVER="http://localhost:8787"
MIC_DEVICE=":1"  # "External Microphone" per `ffmpeg -f avfoundation -list_devices true -i ""`

echo "🎙  Recording ${SECONDS_TO_RECORD}s... speak now"
ffmpeg -y -f avfoundation -i "$MIC_DEVICE" -t "$SECONDS_TO_RECORD" /tmp/talk_in.wav -loglevel error

echo "🤖 Sending to local agent..."
curl -s -m 30 -X POST "$SERVER/voice" -F "audio=@/tmp/talk_in.wav;type=audio/wav" \
  -o /tmp/talk_out.wav -D /tmp/talk_headers.txt

python3 -c "
import base64
with open('/tmp/talk_headers.txt') as f:
    for line in f:
        if line.lower().startswith('x-heard'):
            print('  you said:', base64.b64decode(line.split(\":\",1)[1].strip()).decode())
        if line.lower().startswith('x-reply'):
            print('  agent:   ', base64.b64decode(line.split(\":\",1)[1].strip()).decode())
        if line.lower().startswith('x-ms'):
            print('  latency: ', line.split(':',1)[1].strip(), 'ms')
"

echo "🔊 Playing reply..."
afplay /tmp/talk_out.wav
