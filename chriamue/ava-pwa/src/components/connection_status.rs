use yew::prelude::*;

#[derive(Properties, PartialEq)]
pub struct ConnectionStatusProps {
    #[prop_or_default]
    pub connected: bool,
}

#[component(ConnectionStatus)]
pub fn connection_status(props: &ConnectionStatusProps) -> Html {
    html! {
        <div class="connection-status" role="status">
            <span class={classes!("connection-status__dot", if props.connected { "connection-status__dot--online" } else { "connection-status__dot--offline" })} />
            <span>{if props.connected { "Local AI" } else { "Local AI · offline" }}</span>
        </div>
    }
}
