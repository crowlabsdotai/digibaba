mod config;
mod voice;

pub use config::{ServerConfig, load_config, save_configuration};
pub use voice::VoiceClient;

use gloo::{net::http::Request, timers::callback::Timeout};
use serde::Deserialize;
use wasm_bindgen::JsValue;

#[derive(Debug, thiserror::Error)]
pub enum ApiError {
    #[error("{0}")]
    Message(String),
    #[error("Cannot reach the server. Check address, port, CORS, and HTTP/HTTPS: {0}")]
    Network(#[from] gloo::net::Error),
}

impl From<JsValue> for ApiError {
    fn from(value: JsValue) -> Self {
        let message = value
            .as_string()
            .or_else(|| {
                js_sys::Reflect::get(&value, &JsValue::from_str("message"))
                    .ok()?
                    .as_string()
            })
            .unwrap_or_else(|| {
                "Browser operation failed. Check microphone permission and use HTTPS or localhost."
                    .into()
            });
        Self::Message(message)
    }
}

pub fn error_message(error: ApiError) -> String {
    error.to_string()
}

#[derive(Clone, Default, PartialEq)]
pub struct VoiceReply {
    pub heard: String,
    pub reply: String,
    pub audio_url: String,
}

#[derive(Deserialize)]
struct Health {
    ok: bool,
    model: Option<String>,
}

pub async fn check_connection(base_url: &str) -> Result<String, ApiError> {
    let controller = web_sys::AbortController::new()?;
    let abort = controller.clone();
    let _timeout = Timeout::new(8_000, move || abort.abort());
    let response = Request::get(&format!("{base_url}/health"))
        .credentials(web_sys::RequestCredentials::Omit)
        .abort_signal(Some(&controller.signal()))
        .send()
        .await?;
    if !response.ok() {
        return Err(ApiError::Message(format!(
            "Server returned HTTP {}.",
            response.status()
        )));
    }
    let health: Health = response.json().await?;
    if !health.ok {
        return Err(ApiError::Message("Server health check failed.".into()));
    }
    Ok(health.model.unwrap_or_else(|| "Local AI".into()))
}
