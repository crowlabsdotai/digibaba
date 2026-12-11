workspace "Ava - private city companion" "Hackathon architecture: phone senses, backpack AI, local maps, and optional online search." {
    model {
        walker = person "Walker" "Talks to Ava, explores the city, and follows walking directions."
        web = softwareSystem "Public web" "Search engines and websites. Receives search queries and page requests; no cloud AI."

        ava = softwareSystem "Ava" "A private voice city companion. All speech, reasoning, and vision inference runs on the backpack laptop." {
            phone = container "Ava PWA" "Yew client with Tauri packaging. Planned features: microphone, speaker, GPS, on-demand camera, captions, backend state, and route UI." "Rust / Yew 0.23 (CSR) / WebAssembly / Trunk / Tauri 2"
            server = container "Ava server" "Serves the PWA and signalling; orchestrates voice turns, tool calls, location, camera requests, and live navigation." "Python / FastAPI / Pipecat"
            stt = container "Speech recognition" "Transcribes speech locally; smaller Whisper model is the latency fallback." "mlx-whisper large-v3-turbo"
            llm = container "Reasoning and vision" "One local model handles conversation, camera frames, and tool selection. Runs natively for Metal acceleration." "Ollama / Qwen3-VL-8B-Instruct Q4"
            tts = container "Voice synthesis" "Generates short English spoken replies locally." "Kokoro 82M"
            search = container "Web search" "Self-hosted search proxy; forwards queries to public search engines." "SearXNG / Docker"
            routing = container "Walking routes" "Calculates foot routes using the local Berlin OSM extract." "GraphHopper / Docker"
            places = container "Places and addresses" "Local address and place lookup, including reverse geocoding." "Nominatim / Docker"
        }

        walker -> phone "Speaks, shares location and camera, hears replies, and follows routes"
        phone -> server "Loads PWA and exchanges SDP offers/answers" "HTTPS :8443"
        phone -> server "Streams microphone audio; sends GPS, camera frames, and UI events" "WebRTC audio / RTVI data channel"
        server -> phone "Streams voice; sends state, transcripts, camera requests, routes, and navigation updates" "WebRTC audio / RTVI data channel"
        server -> stt "Transcribes incoming speech" "In-process"
        server -> llm "Sends conversation, tool results, and requested camera frames" "Local API :11434"
        server -> tts "Synthesizes spoken replies" "In-process"
        server -> search "web_search: retrieves top search results" "HTTP / JSON :8888"
        server -> web "read_page: fetches selected pages" "HTTPS via phone mobile data"
        search -> web "Queries public search engines" "HTTPS via phone mobile data"
        server -> places "where_am_i / find_nearby: resolves local places and addresses" "HTTP / JSON :8080"
        server -> routing "directions: calculates walking routes" "HTTP / JSON :8989"

        deploymentEnvironment "Hackathon demo" {
            deploymentNode "Phone" "Browser and mobile hotspot; mobile data supplies internet access." "iOS / Android" {
                containerInstance phone
            }
            deploymentNode "Backpack laptop" "Connected to the phone hotspot over Wi-Fi. All AI inference stays here." "MacBook Pro M4 Pro / 24 GB / macOS" {
                deploymentNode "Native processes" "Server and models run locally; STT and TTS are in-process libraries." "Python / Ollama / Metal" {
                    containerInstance server
                    containerInstance stt
                    containerInstance llm
                    containerInstance tts
                }
                deploymentNode "Docker services" "Local Berlin map services and search proxy." "Docker Desktop" {
                    containerInstance search
                    containerInstance routing
                    containerInstance places
                }
            }
        }
    }

    views {
        systemContext ava "Context" {
            include *
            autoLayout lr
        }
        container ava "Containers" {
            include *
            autoLayout lr
        }
        dynamic ava "VoiceConversation" "A spoken turn with local inference; tool calls are optional between reasoning and speech synthesis." {
            walker -> phone "Asks a question"
            phone -> server "Streams microphone audio"
            server -> stt "Transcribes speech"
            server -> llm "Generates a reply using conversation and sensor context"
            server -> tts "Synthesizes the reply"
            server -> phone "Streams voice and sends captions / state"
            autoLayout lr
        }
        deployment ava "Hackathon demo" "Deployment" {
            include *
            autoLayout lr
        }
        styles {
            element "Element" {
                color #ffffff
                background #2563eb
            }
            element "Person" {
                shape Person
                background #14532d
            }
            element "Software System" {
                background #1e3a8a
            }
            element "Deployment Node" {
                color #172554
                background #eff6ff
            }
        }
    }
}
