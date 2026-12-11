use super::{Icon, IconKind};
use yew::prelude::*;

#[derive(Properties, PartialEq)]
pub struct VoiceControlsProps {
    pub preview_active: bool,
    pub on_microphone: Callback<MouseEvent>,
    pub on_camera: Callback<MouseEvent>,
    pub on_keyboard: Callback<MouseEvent>,
}

#[component(VoiceControls)]
pub fn voice_controls(props: &VoiceControlsProps) -> Html {
    html! {
        <div class="voice-controls" role="group" aria-label="Conversation controls">
            <button type="button" class="btn btn-circle voice-controls__button" aria-label="Choose a photo" title="Choose a photo" onclick={props.on_camera.clone()}><Icon kind={IconKind::Camera} /></button>
            <button type="button" class={classes!("btn", "btn-circle", "voice-controls__button", "voice-controls__button--microphone", props.preview_active.then_some("voice-controls__button--active"))}
                aria-label="Toggle voice animation preview" title="Voice animation preview" aria-pressed={props.preview_active.to_string()} onclick={props.on_microphone.clone()}><Icon kind={IconKind::Microphone} /></button>
            <button type="button" class="btn btn-circle voice-controls__button" aria-label="Type a message" title="Type a message" onclick={props.on_keyboard.clone()}><Icon kind={IconKind::Keyboard} /></button>
        </div>
    }
}
