# Start the Ava PWA development app.
pwa:
    just --justfile "{{justfile_directory()}}/chriamue/ava-pwa/justfile" dev

alias dev := pwa

# Open the architecture workspace at http://localhost:8081 (Ctrl-C to stop).
structurizr:
    docker run --rm -it -p 127.0.0.1:8081:8080 -v "{{justfile_directory()}}/architecture:/usr/local/structurizr" structurizr/structurizr local

# Build and start the Ava voice server + MeloTTS in Docker (needs native Ollama with llama3.2:3b).
server-up:
    docker compose -f "{{justfile_directory()}}/amin/compose.yaml" up -d --build

# Stop the Ava voice server Docker stack.
server-down:
    docker compose -f "{{justfile_directory()}}/amin/compose.yaml" down

# Follow logs of the Ava voice server Docker stack.
server-logs:
    docker compose -f "{{justfile_directory()}}/amin/compose.yaml" logs -f

# Build and run the Ava API mock locally (Ctrl-C to stop).
mock port="8787":
    docker build -t ava-ui-mock "{{justfile_directory()}}/chriamue/mock-server"
    docker run --rm -p {{quote("127.0.0.1:" + port + ":8787")}} ava-ui-mock
