use super::SettingsPage;
use crate::api::{self, VoiceReply};
use crate::components::{
    AuroraBackground, Avatar, Brand, ConnectionStatus, Icon, IconKind, Navigation, Section,
    VoiceControls, Waveform,
};
use wasm_bindgen_futures::spawn_local;
use yew::prelude::*;

#[derive(Clone, Copy, PartialEq)]
enum VoicePhase {
    Idle,
    Starting,
    Recording,
    Sending,
}

#[component(HomePage)]
pub fn home_page() -> Html {
    let client = use_memo((), |_| api::VoiceClient::default());
    let section = use_state(|| Section::Home);
    let config = use_state(api::load_config);
    let connected = use_state(|| false);
    let phase = use_state(|| VoicePhase::Idle);
    let voice_reply = use_state(VoiceReply::default);
    let speaking = use_state(|| false);
    let voice_error = use_state(String::new);
    let in_flight = use_mut_ref(|| false);
    let busy = matches!(
        *phase,
        VoicePhase::Starting | VoicePhase::Recording | VoicePhase::Sending
    );
    {
        let connected = connected.clone();
        use_effect_with((*config).clone(), move |config| {
            let active = std::rc::Rc::new(std::cell::Cell::new(true));
            let valid = active.clone();
            let base_url = config.base_url.clone();
            connected.set(false);
            spawn_local(async move {
                let ok = api::check_connection(&base_url).await.is_ok();
                if valid.get() {
                    connected.set(ok);
                }
            });
            move || active.set(false)
        });
    }
    {
        let client = client.clone();
        use_effect_with((), move |_| move || client.cancel());
    }
    let on_save = {
        let config = config.clone();
        Callback::from(move |next| config.set(next))
    };
    let on_connection = {
        let connected = connected.clone();
        Callback::from(move |ok| connected.set(ok))
    };
    let on_select = {
        let section = section.clone();
        Callback::from(move |next| section.set(next))
    };
    let open = |next| {
        let section = section.clone();
        Callback::from(move |_| section.set(next))
    };
    let on_microphone = {
        let client = client.clone();
        let speaking = speaking.clone();
        let (phase, voice_reply, voice_error, connected, in_flight, config) = (
            phase.clone(),
            voice_reply.clone(),
            voice_error.clone(),
            connected.clone(),
            in_flight.clone(),
            config.clone(),
        );
        Callback::from(move |_| {
            if *in_flight.borrow() {
                return;
            }
            *in_flight.borrow_mut() = true;
            let sending = *phase == VoicePhase::Recording;
            phase.set(if sending {
                VoicePhase::Sending
            } else {
                VoicePhase::Starting
            });
            voice_error.set(String::new());
            if !sending {
                speaking.set(false);
                voice_reply.set(VoiceReply::default());
            }
            let (phase, voice_reply, voice_error, connected, in_flight, config) = (
                phase.clone(),
                voice_reply.clone(),
                voice_error.clone(),
                connected.clone(),
                in_flight.clone(),
                config.clone(),
            );
            let client = client.clone();
            spawn_local(async move {
                if sending {
                    match client.stop_and_send(&config.base_url).await {
                        Ok(reply) => {
                            voice_reply.set(reply);
                            connected.set(true);
                        }
                        Err(error) => {
                            voice_error.set(api::error_message(error));
                            connected.set(false);
                        }
                    }
                    phase.set(VoicePhase::Idle);
                } else {
                    match client.start_recording().await {
                        Ok(_) => phase.set(VoicePhase::Recording),
                        Err(error) => {
                            voice_error.set(api::error_message(error));
                            phase.set(VoicePhase::Idle);
                        }
                    }
                }
                *in_flight.borrow_mut() = false;
            });
        })
    };
    let on_speaking = {
        let speaking = speaking.clone();
        Callback::from(move |_| speaking.set(true))
    };
    let on_speaking_stop = {
        let speaking = speaking.clone();
        Callback::from(move |_| speaking.set(false))
    };
    let panel = match *section {
        Section::Home => Html::default(),
        Section::Chat => html! {
            <div class="home-page__form">
                <label for="message">{"Message Ava"}</label>
                <textarea id="message" class="textarea textarea-bordered home-page__input" placeholder="What would you like to explore?" required=true />
                                <p>{"Draft only. Connect the backend to send messages."}</p>
            </div>
        },
        Section::Photos => html! {
            <div class="home-page__form">
                <label for="photo">{"Choose a photo for Ava"}</label>
                <input id="photo" type="file" accept="image/*" class="file-input file-input-bordered" />
                <p>{"Photo analysis will be available when the backend is connected. Nothing is uploaded."}</p>
            </div>
        },
        Section::Context => {
            html! { <p>{"No location or route yet. Connect the backend to explore nearby places."}</p> }
        }
        Section::Settings => html! {
            <SettingsPage config={(*config).clone()} {on_save} {on_connection} {busy} />
        },
    };
    html! {
        <main class="home-page">
            <AuroraBackground recording={*phase == VoicePhase::Recording} speaking={*speaking} />
            <div class="home-page__halo" aria-hidden="true" />
            <div class="home-page__portrait"><Avatar /></div>
            <header class="home-page__header"><Brand /><ConnectionStatus connected={*connected} /></header>
            <Navigation active={*section} {on_select} />
            <section class="home-page__conversation" aria-label="Talk to Ava">
                <Waveform active={*phase == VoicePhase::Recording} />
                <p class="home-page__voice-state" role="status">{match *phase { VoicePhase::Idle => "Ready when you are", VoicePhase::Starting => "Allow microphone access…", VoicePhase::Recording => "Listening · tap to send", VoicePhase::Sending => "Thinking…" }}</p>
                <VoiceControls recording={*phase == VoicePhase::Recording} disabled={matches!(*phase, VoicePhase::Starting | VoicePhase::Sending)} {on_microphone} on_camera={open(Section::Photos)} on_keyboard={open(Section::Chat)} />
                <p class="home-page__hint">{if *phase == VoicePhase::Recording { "Tap the microphone again to stop recording and send." } else { "Tap the microphone to record. Configure your server in Settings." }}</p>
                {if !voice_error.is_empty() { html! { <p class="home-page__error" role="alert">{&*voice_error}</p> } } else { Html::default() }}
                {if !voice_reply.audio_url.is_empty() {
                    html! {
                        <div class="home-page__reply">
                            <p><strong>{"You: "}</strong>{&voice_reply.heard}</p>
                            <p><strong>{"Ava: "}</strong>{&voice_reply.reply}</p>
                            <audio
                                controls=true
                                autoplay=true
                                src={voice_reply.audio_url.clone()}
                                aria-label="Ava's spoken reply"
                                onplaying={on_speaking}
                                onpause={on_speaking_stop.clone()}
                                onwaiting={on_speaking_stop.clone()}
                                onended={on_speaking_stop.clone()}
                                onerror={on_speaking_stop}
                            />
                        </div>
                    }
                } else { Html::default() }}
            </section>
            {if *section != Section::Home {
                html! {
                    <aside class="card home-page__panel" aria-label={section.label()}>
                        <div class="home-page__panel-header">
                            <h2>{section.label()}</h2>
                            <button type="button" class="btn btn-circle btn-ghost" aria-label="Back to home" onclick={open(Section::Home)}><Icon kind={IconKind::Close} /></button>
                        </div>
                        {panel}
                    </aside>
                }
            } else { Html::default() }}
        </main>
    }
}
