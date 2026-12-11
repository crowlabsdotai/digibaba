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
welcome screen; navigation opens preview panels for chat, photos, context, and settings.
The microphone button toggles a waveform animation preview; it does not record audio.
The connection indicator remains offline until backend integration is implemented.

The avatar was extracted from the provided reference using the built-in image
editor with a transparent background. Prompt: preserve the avatar's face, hair,
pose, clothing and lighting; frame head and shoulders with the hand; remove the
surrounding UI, labels, halo, waveform and controls.
