use yew::prelude::*;

#[derive(Clone, Copy, PartialEq)]
pub enum IconKind {
    Home,
    Chat,
    Image,
    Layers,
    Settings,
    Camera,
    Microphone,
    Keyboard,
    Close,
}

#[derive(Properties, PartialEq)]
pub struct IconProps {
    pub kind: IconKind,
}

#[component(Icon)]
pub fn icon(props: &IconProps) -> Html {
    let path = match props.kind {
        IconKind::Home => "M3 10 12 3 21 10 V21 H15 V14 H9 V21 H3 Z",
        IconKind::Chat => {
            "M21 11 A9 8 0 0 1 7 18 L3 21 4 15 A9 8 0 1 1 21 11 M8 10 H8.01 M12 10 H12.01 M16 10 H16.01"
        }
        IconKind::Image => {
            "M4 3 H20 Q21 3 21 4 V20 Q21 21 20 21 H4 Q3 21 3 20 V4 Q3 3 4 3 M3 17 9 11 13 15 17 11 21 15 M8 7 H8.01"
        }
        IconKind::Layers => "M3 7 12 2 21 7 12 12 Z M3 12 12 17 21 12 M3 17 12 22 21 17",
        IconKind::Settings => {
            "M9 3 H15 L16 6 19 7 22 10 20 13 20 17 17 20 13 20 10 22 7 19 6 16 3 15 V9 L6 8 7 5 Z M16 12 A4 4 0 1 1 8 12 A4 4 0 1 1 16 12"
        }
        IconKind::Camera => {
            "M3 6 H7 L9 3 H15 L17 6 H21 V21 H3 Z M16 13 A4 4 0 1 1 8 13 A4 4 0 1 1 16 13 M18 9 H18.01"
        }
        IconKind::Microphone => {
            "M8 5 A4 4 0 0 1 16 5 V12 A4 4 0 0 1 8 12 Z M5 10 V12 A7 7 0 0 0 19 12 V10 M12 19 V23 M8 23 H16"
        }
        IconKind::Keyboard => {
            "M2 5 H22 V20 H2 Z M6 9 H6.01 M10 9 H10.01 M14 9 H14.01 M18 9 H18.01 M6 12 H6.01 M10 12 H10.01 M14 12 H14.01 M18 12 H18.01 M7 16 H17"
        }
        IconKind::Close => "M6 6 18 18 M6 18 18 6",
    };
    html! {
        <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d={path} />
        </svg>
    }
}
