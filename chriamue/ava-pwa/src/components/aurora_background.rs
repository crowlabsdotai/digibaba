use yew::prelude::*;

#[derive(Properties, PartialEq)]
pub(crate) struct AuroraBackgroundProps {
    pub recording: bool,
    pub speaking: bool,
}

#[component(AuroraBackground)]
pub(crate) fn aurora_background(props: &AuroraBackgroundProps) -> Html {
    let class = classes!(
        "aurora-background",
        props.recording.then_some("aurora-background--recording"),
        props.speaking.then_some("aurora-background--speaking"),
    );
    html! { <div {class} aria-hidden="true" /> }
}
