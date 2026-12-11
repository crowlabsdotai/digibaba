# Ava PWA

Rust / Yew 0.23 client with Trunk and Tauri 2 packaging.

## Development

From the Ava PWA directory, run `just dev` for desktop or `just android-dev`
for an Android device or emulator. Both commands start Trunk through Tauri.

Requires Rust, the WebAssembly target (`rustup target add wasm32-unknown-unknown`),
Trunk, the Tauri CLI, and just. Android also requires the Android SDK/NDK and
one-time project setup with `cargo tauri android init`.
See the [Tauri development guide](https://v2.tauri.app/develop/).

## Recommended IDE Setup

[VS Code](https://code.visualstudio.com/) + [Tauri](https://marketplace.visualstudio.com/items?itemName=tauri-apps.tauri-vscode) + [rust-analyzer](https://marketplace.visualstudio.com/items?itemName=rust-lang.rust-analyzer).

## Structure

- `src/app.rs`: application entry component.
- `src/pages/`: full-page compositions, starting with `HomePage`.
- `src/components/`: reusable UI, `Avatar`, `Brand`, `ConnectionStatus`, `Navigation`, `Waveform`, `VoiceControls`, and shared SVG icons.
- `assets/images/`: transparent Ava avatar portrait.
- `styles/index.css`: imports-only CSS entry point.
- `styles/base/`, `styles/components/`, `styles/pages/`: BEM styles using Tailwind `@apply` and DaisyUI theme tokens.
- `styles/vendors.css`: Tailwind and DaisyUI configuration (Dracula theme).

Trunk compiles `styles/index.css` directly through `tailwind-css-extra`, which bundles
Tailwind CSS and DaisyUI. The tool version is pinned in `Trunk.toml`; Trunk downloads
it on first use. No Node.js, npm, or package manifest is required.
Trunk also copies `assets/` into the build output. The home page replaces the template
welcome screen. Chat, photos, and context remain preview panels.

## Server settings and voice

Open **Settings** in the sidebar. Set the Docker host's address (for example,
`http://192.168.1.20`) and port `8787`, then **Save** and **Test connection**.
The endpoint is saved in this device's browser storage. Use `localhost` only when
running the PWA on the server machine; on a phone, use the laptop's LAN address.

Tap the microphone to start recording; tap again to stop and upload. The app posts
multipart form data with field `audio` to `/voice`, shows the base64-decoded
`X-Heard` and `X-Reply` headers, and plays the returned WAV. The audio player
also lets you start playback manually if the browser blocks autoplay.
Recordings are released from the microphone before upload; requests time out
after two minutes. Leaving the app component cancels capture and pending upload.

Start the backend from its server directory with `docker compose up --build`.
The Compose stack publishes port `8787`. Set `CORS_ORIGINS` to the PWA origin
when serving it from a different host, for example `https://ava.example.test`.
The default CORS list permits localhost development and the Tauri app origin.
After changing CORS, recreate the server container.

Browser microphone access requires localhost or a trusted HTTPS origin.
For a phone, serve the PWA through HTTPS and expose the backend through HTTPS
as well to avoid mixed-content blocking. A LAN HTTP address alone does not grant
browser microphone access. In Settings, include `https://` for a TLS backend.

For `just dev` on macOS, fully restart the app after changing `Info.plist`.
The native build tracks that file and embeds its microphone usage description.
If access was denied, enable Ava (or the terminal hosting the development process)
under System Settings → Privacy & Security → Microphone, then restart the app.

The integration is implemented in Rust: Yew manages UI state, Gloo handles HTTP,
local storage, event listeners and timeouts, and `web-sys` handles microphone
capture and browser audio blobs. No custom JavaScript bridge or Node.js is needed.
Run `cargo test -p ava-pwa-ui` for configuration, transcript, and media-format checks.

The avatar was extracted from the provided reference using the built-in image
editor with a transparent background. Prompt: preserve the avatar's face, hair,
pose, clothing and lighting; frame head and shoulders with the hand; remove the
surrounding UI, labels, halo, waveform and controls.
