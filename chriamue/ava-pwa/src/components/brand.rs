use yew::prelude::*;

#[component(Brand)]
pub fn brand() -> Html {
    html! {
        <div class="brand">
            <svg class="brand__mark" viewBox="0 0 144 32" role="img" aria-label="Ava">
                <path d="M3 27 19 5 35 27 M55 5 71 27 87 5 M107 27 123 5 139 27" />
            </svg>
            <p class="brand__tagline">{"Your Personal AI"}</p>
        </div>
    }
}
