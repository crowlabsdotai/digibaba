# Ava API mock

From the repository root:

```sh
just mock
```

Open the Ava UI and set the server address to `http://localhost` and port to
`8787`. Save, then test the connection. In the browser, use the localhost URL
from `just browser` so microphone capture is available.

The mock implements `/health`, `/stt`, `/chat`, `/reset`, `/vision`, `/tts`,
`/voice`, and `/see`. Uploads produce random fixture transcripts and replies
without inference. Voice replies include spoken WAV audio and transcript headers.
If port 8787 is already in use, run `just mock 8789` and use port 8789
in Settings. The mock allows all origins by default for local UI testing.
