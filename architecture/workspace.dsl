workspace "Ava - private city companion" "Hackathon architecture: phone senses, backpack AI, local maps, and optional online search." {
    model {
        walker = person "Walker" "Talks to Ava, explores the city, and follows walking directions."
        web = softwareSystem "Public web" "Search engines and websites. Receives search queries and page requests; no cloud AI."

        ava = softwareSystem "Ava" "A private voice city companion. All speech, reasoning, and vision inference runs on the backpack laptop." {
            phone = container "Ava PWA" "Yew client with Tauri packaging. Planned features: microphone, speaker, GPS, on-demand camera, captions, backend state, and route UI." "Rust / Yew 0.23 (CSR) / WebAssembly / Trunk / Tauri 2"
            server = container "Ava server" "Serves the PWA and signalling; orchestrates voice turns, tool calls, location, camera requests, and live navigation." "Python / FastAPI / Pipecat"
            stt = container "Speech recognition" "Transcribes speech locally; smaller Whisper model is the latency fallback." "mlx-whisper large-v3-turbo"
            llm = container "Reasoning and vision" "Qwen runs locally inside an Ollama Docker container; handles conversation, camera frames, and tool selection." "Ollama / Qwen3-VL-8B-Instruct Q4 / Docker"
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
        server -> web "read_page: fetches selected pages" "HTTPS via router internet uplink"
        search -> web "Queries public search engines" "HTTPS via router internet uplink"
        server -> places "where_am_i / find_nearby: resolves local places and addresses" "HTTP / JSON :8080"
        server -> routing "directions: calculates walking routes" "HTTP / JSON :8989"

        deploymentEnvironment "Hackathon demo" {
            network = deploymentNode "Local network" "PWA device and backend host share a router. Inference stays on the backend host." "LAN" {
                router = infrastructureNode "Router" "Connects the PWA device and backend host; optional internet uplink for web tools." "Wi-Fi / Ethernet router"
                phoneNode = deploymentNode "PWA device" "Phone running the Ava PWA, connected to the router." "iOS / Android browser" {
                    pwaInstance = containerInstance phone
                }
                backendNode = deploymentNode "Backend host" "Local laptop connected to the router; runs the backend, AI, and maps." "MacBook Pro M4 Pro / 24 GB / macOS" {
                    deploymentNode "Native processes" "Server with in-process speech recognition and synthesis." "Python / FastAPI / Pipecat" {
                        backendInstance = containerInstance server
                        containerInstance stt
                        containerInstance tts
                    }
                    deploymentNode "Docker services" "Local inference, Berlin map services, and search proxy." "Docker Desktop" {
                        deploymentNode "Ollama container" "Runs Qwen locally. No cloud LLM API." "Docker / ollama/ollama" {
                            ollamaInstance = containerInstance llm
                        }
                        containerInstance search
                        containerInstance routing
                        containerInstance places
                    }
                }
                pwaInstance -> router "Connects to the local network" "Wi-Fi"
                backendInstance -> router "Connects to the local network" "Wi-Fi / Ethernet"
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
        deployment ava "Hackathon demo" "LocalLLMDeployment" "Router connections and local Qwen inference inside an Ollama Docker container." {
            include pwaInstance backendInstance ollamaInstance router
            autoLayout lr
        }
        styles {
            element "Element" {
                color #ffffff
                background #2563eb
            }
            element "Infrastructure Node" {
                shape Hexagon
                background #0f766e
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
