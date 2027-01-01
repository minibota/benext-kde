"use strict";

const screenLink = document.querySelector(".screen");
const original = document.querySelector("#original");
const image = document.querySelector("#image");
const views = document.querySelectorAll("[data-view]");
const themes = document.querySelectorAll("[data-theme]");
let selected = views[0];

function render(view, theme) {
    selected = view;
    document.documentElement.dataset.mode = theme;
    const url = `assets/${view.dataset.view}-${theme}.png`;
    image.src = url;
    image.alt = `${view.dataset.alt} in BeNext ${theme}`;
    screenLink.href = original.href = url;
    for (const button of views) button.setAttribute("aria-pressed", String(button === view));
    for (const button of themes) button.setAttribute("aria-pressed", String(button.dataset.theme === theme));
}

for (const button of views) {
    button.addEventListener("click", () => render(button, document.documentElement.dataset.mode));
}
for (const button of themes) {
    button.addEventListener("click", () => render(selected, button.dataset.theme));
}
if (matchMedia("(prefers-color-scheme: dark)").matches) render(selected, "Dark");
document.querySelector(".toolbar").hidden = false;

if (navigator.clipboard?.writeText) {
    const copy = document.querySelector("#copy");
    const command = document.querySelector("#command");
    const feedback = document.querySelector("#feedback");
    copy.hidden = false;
    let timer;
    copy.addEventListener("click", async () => {
        clearTimeout(timer);
        try {
            await navigator.clipboard.writeText(command.textContent);
            copy.textContent = "Copied";
            feedback.textContent = "Command copied.";
        } catch {
            feedback.textContent = "Select the command and copy it manually.";
        }
        timer = setTimeout(() => {
            copy.textContent = "Copy";
            feedback.textContent = "";
        }, 3000);
    });
}
