use super::{ApiError, VoiceReply};
use base64::{Engine, engine::general_purpose::STANDARD};
use futures_channel::oneshot;
use gloo::{events::EventListener, net::http::Request, timers::callback::Timeout};
use std::{
    cell::{Cell, RefCell},
    rc::Rc,
};
use wasm_bindgen::JsCast;
use wasm_bindgen_futures::JsFuture;
use web_sys::{
    AbortController, Blob, BlobEvent, BlobPropertyBag, FormData, MediaRecorder,
    MediaRecorderOptions, MediaStream, MediaStreamConstraints, MediaStreamTrack, RecordingState,
    RequestCredentials, Url,
};

struct Microphone(MediaStream);
impl Drop for Microphone {
    fn drop(&mut self) {
        for track in self.0.get_tracks() {
            if let Ok(track) = track.dyn_into::<MediaStreamTrack>() {
                track.stop();
            }
        }
    }
}

struct Recording {
    recorder: MediaRecorder,
    microphone: Microphone,
    finished: oneshot::Receiver<Result<Blob, ApiError>>,
    _listeners: Vec<EventListener>,
}

#[derive(Default)]
pub struct VoiceClient {
    recording: RefCell<Option<Recording>>,
    cancelled: Cell<bool>,
    request: RefCell<Option<AbortController>>,
    reply_url: RefCell<Option<String>>,
}

impl VoiceClient {
    pub async fn start_recording(&self) -> Result<(), ApiError> {
        if self.cancelled.get() || self.recording.borrow().is_some() {
            return Err(ApiError::Message(
                "Recording is cancelled or already active.".into(),
            ));
        }
        let window = web_sys::window()
            .ok_or_else(|| ApiError::Message("Microphone recording requires a browser.".into()))?;
        let devices = window.navigator().media_devices().map_err(|_| {
            ApiError::Message("Microphone access requires HTTPS or localhost.".into())
        })?;
        let constraints = MediaStreamConstraints::new();
        constraints.set_audio_bool(true);
        let stream = JsFuture::from(devices.get_user_media_with_constraints(&constraints)?)
            .await
            .map_err(microphone_error)?
            .dyn_into::<MediaStream>()?;
        let microphone = Microphone(stream);
        if self.cancelled.get() {
            return Err(ApiError::Message("Recording cancelled.".into()));
        }
        let options = MediaRecorderOptions::new();
        if let Some(mime) = [
            "audio/webm;codecs=opus",
            "audio/mp4",
            "audio/ogg;codecs=opus",
        ]
        .into_iter()
        .find(|mime| MediaRecorder::is_type_supported(mime))
        {
            options.set_mime_type(mime);
        }
        let recorder = MediaRecorder::new_with_media_stream_and_media_recorder_options(
            &microphone.0,
            &options,
        )?;
        let chunks = js_sys::Array::new();
        let data_chunks = chunks.clone();
        let data = EventListener::new(&recorder, "dataavailable", move |event| {
            if let Some(blob) = event
                .dyn_ref::<BlobEvent>()
                .and_then(BlobEvent::data)
                .filter(|b| b.size() > 0.0)
            {
                data_chunks.push(&blob);
            }
        });
        let (sender, finished) = oneshot::channel();
        let sender = Rc::new(RefCell::new(Some(sender)));
        let stopped_sender = sender.clone();
        let mime = recorder.mime_type();
        let stopped = EventListener::new(&recorder, "stop", move |_| {
            let options = BlobPropertyBag::new();
            options.set_type(&mime);
            let result =
                Blob::new_with_blob_sequence_and_options(&chunks, &options).map_err(ApiError::from);
            if let Some(sender) = stopped_sender.borrow_mut().take() {
                let _ = sender.send(result);
            }
        });
        let error_stream = microphone.0.clone();
        let failed = EventListener::new(&recorder, "error", move |_| {
            for track in error_stream.get_tracks() {
                if let Ok(track) = track.dyn_into::<MediaStreamTrack>() {
                    track.stop();
                }
            }
            if let Some(sender) = sender.borrow_mut().take() {
                let _ = sender.send(Err(ApiError::Message(
                    "Audio recording failed. Try again.".into(),
                )));
            }
        });
        recorder.start()?;
        self.recording.replace(Some(Recording {
            recorder,
            microphone,
            finished,
            _listeners: vec![data, stopped, failed],
        }));
        Ok(())
    }

    pub async fn stop_and_send(&self, base_url: &str) -> Result<VoiceReply, ApiError> {
        let recording = self
            .recording
            .borrow_mut()
            .take()
            .ok_or_else(|| ApiError::Message("No recording is active.".into()))?;
        if recording.recorder.state() != RecordingState::Inactive {
            recording.recorder.stop()?;
        }
        let audio = recording
            .finished
            .await
            .map_err(|_| ApiError::Message("Recording cancelled.".into()))??;
        drop(recording.microphone);
        if self.cancelled.get() {
            return Err(ApiError::Message("Recording cancelled.".into()));
        }
        if audio.size() == 0.0 {
            return Err(ApiError::Message("No audio captured. Record again.".into()));
        }
        let extension = audio_extension(&audio.type_());
        let form = FormData::new()?;
        form.append_with_blob_and_filename("audio", &audio, &format!("recording.{extension}"))?;
        let controller = AbortController::new()?;
        let abort = controller.clone();
        let _timeout = Timeout::new(120_000, move || abort.abort());
        self.request.replace(Some(controller.clone()));
        let result = async {
            let response = Request::post(&format!("{base_url}/voice"))
                .credentials(RequestCredentials::Omit)
                .abort_signal(Some(&controller.signal()))
                .body(form)?
                .send()
                .await?;
            if !response.ok() {
                return Err(ApiError::Message(format!(
                    "Server returned HTTP {}.",
                    response.status()
                )));
            }
            let content_type = response.headers().get("Content-Type").unwrap_or_default();
            if !content_type.starts_with("audio/") {
                return Err(ApiError::Message("Server did not return audio.".into()));
            }
            let heard = decode_header(response.headers().get("X-Heard"))?;
            let reply = decode_header(response.headers().get("X-Reply"))?;
            let bytes = response.binary().await?;
            if self.cancelled.get() {
                return Err(ApiError::Message("Request cancelled.".into()));
            }
            if bytes.is_empty() {
                return Err(ApiError::Message("Server returned empty audio.".into()));
            }
            let parts = js_sys::Array::new();
            parts.push(&js_sys::Uint8Array::from(bytes.as_slice()));
            let options = BlobPropertyBag::new();
            options.set_type(&content_type);
            let blob = Blob::new_with_u8_array_sequence_and_options(&parts, &options)?;
            let audio_url = Url::create_object_url_with_blob(&blob)?;
            if let Some(previous) = self.reply_url.replace(Some(audio_url.clone())) {
                let _ = Url::revoke_object_url(&previous);
            }
            Ok(VoiceReply {
                heard,
                reply,
                audio_url,
            })
        }
        .await;
        self.request.take();
        result
    }

    pub fn cancel(&self) {
        self.cancelled.set(true);
        if let Some(recording) = self.recording.take() {
            let _ = recording.recorder.stop();
        }
        if let Some(request) = self.request.take() {
            request.abort();
        }
        if let Some(url) = self.reply_url.take() {
            let _ = Url::revoke_object_url(&url);
        }
    }
}

fn microphone_error(error: wasm_bindgen::JsValue) -> ApiError {
    let name = js_sys::Reflect::get(&error, &"name".into())
        .ok()
        .and_then(|name| name.as_string())
        .unwrap_or_default();
    match name.as_str() {
        "NotAllowedError" | "PermissionDeniedError" => ApiError::Message(
            "Microphone permission blocked. On macOS, enable Ava (or your terminal when using just dev) in System Settings → Privacy & Security → Microphone, then fully quit and restart the app. In a browser, allow microphone access in site settings and use HTTPS or localhost.".into(),
        ),
        "NotFoundError" => ApiError::Message("No microphone found. Connect a microphone and try again.".into()),
        "NotReadableError" => ApiError::Message("The microphone is unavailable. Check your input device and other apps using it.".into()),
        _ => ApiError::from(error),
    }
}

impl Drop for VoiceClient {
    fn drop(&mut self) {
        self.cancel();
    }
}

fn audio_extension(mime: &str) -> &'static str {
    if mime.contains("mp4") {
        "m4a"
    } else if mime.contains("ogg") {
        "ogg"
    } else {
        "webm"
    }
}

fn decode_header(value: Option<String>) -> Result<String, ApiError> {
    let bytes = STANDARD
        .decode(value.unwrap_or_default())
        .map_err(|_| ApiError::Message("Invalid transcript encoding from server.".into()))?;
    String::from_utf8(bytes)
        .map_err(|_| ApiError::Message("Invalid transcript text from server.".into()))
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn decodes_unicode_transcripts() -> Result<(), ApiError> {
        assert_eq!(
            decode_header(Some(STANDARD.encode("Let’s go!")))?,
            "Let’s go!"
        );
        assert_eq!(decode_header(None)?, "");
        assert!(decode_header(Some("!invalid!".into())).is_err());
        Ok(())
    }
    #[test]
    fn matches_audio_filenames_to_browser_formats() {
        assert_eq!(audio_extension("audio/mp4"), "m4a");
        assert_eq!(audio_extension("audio/ogg;codecs=opus"), "ogg");
        assert_eq!(audio_extension("audio/webm;codecs=opus"), "webm");
    }
}
