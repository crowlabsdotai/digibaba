use yew::prelude::*;

#[derive(Properties, PartialEq)]
pub struct WaveformProps {
    #[prop_or_default]
    pub active: bool,
}

#[component(Waveform)]
pub fn waveform(props: &WaveformProps) -> Html {
    let heights = [
        4, 6, 8, 12, 24, 42, 30, 18, 8, 12, 22, 38, 64, 86, 56, 32, 18, 12, 8, 10, 14, 26, 18, 8, 4,
    ];
    html! {
        <div class={classes!("waveform", props.active.then_some("waveform--active"))} aria-hidden="true">
            {for heights.iter().enumerate().map(|(i, height)| html! {
                <span class="waveform__bar" style={format!("--bar-height: {height}%; --bar-delay: {}ms", i * 55)} />
            })}
        </div>
    }
}
