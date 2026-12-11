use crate::components::{
    Avatar, Brand, ConnectionStatus, Icon, IconKind, Navigation, Section, VoiceControls, Waveform,
};
use yew::prelude::*;

#[component(HomePage)]
pub fn home_page() -> Html {
    let section = use_state(|| Section::Home);
    let preview = use_state(|| false);
    let on_select = {
        let section = section.clone();
        Callback::from(move |next| section.set(next))
    };
    let open = |next| {
        let section = section.clone();
        Callback::from(move |_| section.set(next))
    };
    let on_microphone = {
        let preview = preview.clone();
        Callback::from(move |_| preview.set(!*preview))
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
            <dl class="home-page__settings">
                <dt>{"Inference"}</dt><dd>{"Local Qwen via Ollama"}</dd>
                <dt>{"Connection"}</dt><dd>{"Backend offline"}</dd>
                <dt>{"Voice"}</dt><dd>{"English"}</dd>
            </dl>
        },
    };
    html! {
        <main class="home-page">
            <div class="home-page__halo" aria-hidden="true" />
            <div class="home-page__portrait"><Avatar /></div>
            <header class="home-page__header"><Brand /><ConnectionStatus connected={false} /></header>
            <Navigation active={*section} {on_select} />
            <section class="home-page__conversation" aria-label="Talk to Ava">
                <Waveform active={*preview} />
                <p class="home-page__voice-state" role="status">{if *preview { "Voice preview" } else { "Ready when you are" }}</p>
                <VoiceControls preview_active={*preview} {on_microphone} on_camera={open(Section::Photos)} on_keyboard={open(Section::Chat)} />
                <p class="home-page__hint">{"Preview mode · connect backend to talk"}</p>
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
