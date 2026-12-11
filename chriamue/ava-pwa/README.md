# Tauri + Yew

This template should help get you started developing with Tauri and Yew.

## Development

From the Ava PWA directory, run `just dev` for desktop or `just android-dev`
for an Android device or emulator. Both commands start Trunk through Tauri.

Requires Rust, the WebAssembly target (`rustup target add wasm32-unknown-unknown`),
Trunk, the Tauri CLI, and just. Android also requires the Android SDK/NDK and
one-time project setup with `cargo tauri android init`.
See the [Tauri development guide](https://v2.tauri.app/develop/).

## Recommended IDE Setup

[VS Code](https://code.visualstudio.com/) + [Tauri](https://marketplace.visualstudio.com/items?itemName=tauri-apps.tauri-vscode) + [rust-analyzer](https://marketplace.visualstudio.com/items?itemName=rust-lang.rust-analyzer).
