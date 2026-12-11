use yew::prelude::*;

#[derive(Properties, PartialEq)]
pub struct AvatarProps {
    #[prop_or_default]
    pub class: Classes,
}

#[component(Avatar)]
pub fn avatar(props: &AvatarProps) -> Html {
    html! {
        <img
            class={classes!("avatar", props.class.clone())}
            src="assets/images/ava-avatar.png"
            alt="Ava, with pale lavender curls and a softly illuminated white jacket"
            width="1254"
            height="1254"
        />
    }
}
