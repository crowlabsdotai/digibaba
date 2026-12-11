use yew::prelude::*;

use crate::components::Avatar;

#[component(HomePage)]
pub fn home_page() -> Html {
    html! {
        <main class="home-page">
            <header class="home-page__header">
                <h1 class="home-page__title">{"AVA"}</h1>
                <p class="home-page__subtitle">{"Your Personal AI"}</p>
            </header>
            <div class="home-page__portrait">
                <Avatar />
            </div>
        </main>
    }
}
