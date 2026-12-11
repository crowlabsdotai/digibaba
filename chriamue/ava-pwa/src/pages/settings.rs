use crate::api::{self, ServerConfig};
use wasm_bindgen_futures::spawn_local;
use web_sys::HtmlInputElement;
use yew::prelude::*;

#[derive(Properties, PartialEq)]
pub struct SettingsPageProps {
    pub config: ServerConfig,
    pub on_save: Callback<ServerConfig>,
    pub on_connection: Callback<bool>,
    pub busy: bool,
}

#[component(SettingsPage)]
pub fn settings_page(props: &SettingsPageProps) -> Html {
    let server_ref = use_node_ref();
    let port_ref = use_node_ref();
    let feedback = use_state(String::new);
    let testing = use_state(|| false);
    let on_submit = {
        let server_ref = server_ref.clone();
        let port_ref = port_ref.clone();
        let feedback = feedback.clone();
        let on_save = props.on_save.clone();
        Callback::from(move |event: SubmitEvent| {
            event.prevent_default();
            if let (Some(server), Some(port)) = (
                server_ref.cast::<HtmlInputElement>(),
                port_ref.cast::<HtmlInputElement>(),
            ) {
                match api::save_configuration(&server.value(), &port.value()) {
                    Ok(config) => {
                        on_save.emit(config);
                        feedback.set("Server settings saved on this device.".into());
                    }
                    Err(error) => feedback.set(api::error_message(error)),
                }
            }
        })
    };
    let on_test = {
        let config = props.config.clone();
        let feedback = feedback.clone();
        let testing = testing.clone();
        let on_connection = props.on_connection.clone();
        Callback::from(move |_| {
            testing.set(true);
            feedback.set("Checking saved server…".into());
            let (config, feedback, testing, on_connection) = (
                config.clone(),
                feedback.clone(),
                testing.clone(),
                on_connection.clone(),
            );
            spawn_local(async move {
                match api::check_connection(&config.base_url).await {
                    Ok(model) => {
                        on_connection.emit(true);
                        feedback.set(format!("Connected · {}", model));
                    }
                    Err(error) => {
                        on_connection.emit(false);
                        feedback.set(api::error_message(error));
                    }
                }
                testing.set(false);
            });
        })
    };
    html! {
        <section class="settings-page">
            <form class="settings-page__form" onsubmit={on_submit}>
                <label for="server-address">{"Server address"}</label>
                <input ref={server_ref} id="server-address" class="input input-bordered settings-page__input" type="text" value={props.config.server.clone()} placeholder="http://192.168.1.20" required=true disabled={props.busy || *testing} />
                <label for="server-port">{"Port"}</label>
                <input ref={port_ref} id="server-port" class="input input-bordered settings-page__input" type="number" min="1" max="65535" value={props.config.port.clone()} required=true disabled={props.busy || *testing} />
                <p class="settings-page__help">{"Use the Docker host's address, not the container name. Default port: 8787. Use https:// when the server has TLS."}</p>
                <div class="settings-page__actions">
                    <button class="btn btn-primary" type="submit" disabled={props.busy || *testing}>{"Save"}</button>
                    <button class="btn btn-outline" type="button" onclick={on_test} disabled={props.busy || *testing}>{if *testing { "Checking…" } else { "Test connection" }}</button>
                </div>
            </form>
            <p class="settings-page__endpoint">{format!("Saved endpoint: {}", props.config.base_url)}</p>
            <p class="settings-page__feedback" role="status">{&*feedback}</p>
        </section>
    }
}
