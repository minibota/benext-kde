// Plasma may already have cleared the old panels when loading a global layout.
// Keep a usable panel even if only the global theme was copied manually.
if (loadTemplate("org.minibota.beryllium.panel") === false)
    loadTemplate("org.kde.plasma.desktop.defaultPanel")
