use super::{Icon, IconKind};
use yew::prelude::*;

#[derive(Clone, Copy, PartialEq)]
pub enum Section {
    Home,
    Chat,
    Photos,
    Context,
    Settings,
}

impl Section {
    pub fn label(self) -> &'static str {
        match self {
            Self::Home => "Home",
            Self::Chat => "Chat",
            Self::Photos => "Photos",
            Self::Context => "Context",
            Self::Settings => "Settings",
        }
    }
}

#[derive(Properties, PartialEq)]
pub struct NavigationProps {
    pub active: Section,
    pub on_select: Callback<Section>,
}

#[component(Navigation)]
pub fn navigation(props: &NavigationProps) -> Html {
    let entries = [
        (Section::Home, IconKind::Home),
        (Section::Chat, IconKind::Chat),
        (Section::Photos, IconKind::Image),
        (Section::Context, IconKind::Layers),
        (Section::Settings, IconKind::Settings),
    ];
    html! {
        <nav class="navigation" aria-label="Main navigation">
            {for entries.into_iter().map(|(section, icon)| {
                let on_select = props.on_select.clone();
                html! {
                    <button type="button" class={classes!("btn", "btn-circle", "btn-ghost", "navigation__item", (props.active == section).then_some("navigation__item--active"))}
                        aria-label={section.label()} title={section.label()} aria-current={(props.active == section).then_some("page")}
                        onclick={Callback::from(move |_| on_select.emit(section))}>
                        <Icon kind={icon} />
                    </button>
                }
            })}
        </nav>
    }
}
