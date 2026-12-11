# Ava API mock

From the repository root:

```sh
docker build -t ava-ui-mock mock-server
docker run --rm -p 127.0.0.1:8787:8787 ava-ui-mock
```

Open the Ava UI and set the server address to `http://localhost` and port to
`8787`. Save, then test the connection. In the browser, use the localhost URL
from `just browser` so microphone capture is available.

The mock implements `/health`, `/stt`, `/chat`, `/reset`, `/vision`, `/tts`,
`/voice`, and `/see`. Uploads produce random fixture transcripts and replies
without inference. Voice replies include spoken WAV audio and transcript headers.
If port 8787 is already in use, publish `127.0.0.1:8789:8787` and use port 8789
in Settings. The mock allows all origins by default for local UI testing.
