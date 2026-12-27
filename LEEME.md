# Recursos de Beryllium

Consulta [la instalación completa](README.md) para compilar y activar la decoración. Los recursos de usuario se instalan en `$XDG_DATA_HOME`, normalmente `~/.local/share`. Ambas variantes se copian siempre.

## Konsole

En la configuración del perfil abre Apariencia y elige Beryllium Light o Beryllium Dark. Las paletas residen en `konsole/`. El instalador no modifica tu prompt ni tus perfiles de terminal.

## Chrome y Firefox

En Chrome abre `chrome://extensions`, activa el modo desarrollador y prueba Cargar descomprimida sobre la carpeta instalada `beryllium/chrome/Light` o `beryllium/chrome/Dark`. Conserva esa carpeta. El navegador controla la forma de las pestañas y puede modificar colores.

En Firefox abre `about:debugging#/runtime/this-firefox` y usa Cargar complemento temporal con el archivo `manifest.json` de la carpeta instalada `beryllium/firefox/Light` o `beryllium/firefox/Dark`. La prueba termina al reiniciar. El instalador genera dos archivos ZIP sin firma para su posible envío a Mozilla.

Los temas no contienen JavaScript ni solicitan permisos. Ni la instalación ni el cambio de paleta de Plasma modifican los perfiles de los navegadores. Las aplicaciones Flatpak pueden requerir importar los archivos desde su propio entorno.

Si ya habías instalado los recursos de la versión 0.1, los archivos idénticos se reutilizan. Si hay archivos diferentes o enlaces en el destino, el instalador se detiene antes de compilar. Para retirar los recursos, cambia primero los temas en las aplicaciones y elimina solo los archivos de Beryllium.
