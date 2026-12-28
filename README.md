# Beryllium KDE · 0.4.0

Un escritorio de Plasma 6 inspirado en BeOS. La ventana activa lleva una pestaña amarilla. El azul identifica la selección y las carpetas. El rojo se reserva para tareas que reclaman atención. **Light es la variante inicial. El instalador incluye Light y Dark en la misma operación.**

| Light | Dark |
| --- | --- |
| ![Escritorio claro](plasma/look-and-feel/org.minibota.beryllium.light/contents/previews/preview.png) | ![Escritorio oscuro](plasma/look-and-feel/org.minibota.beryllium.dark/contents/previews/preview.png) |
| ![SDDM claro](docs/sddm-Light.png) | ![SDDM oscuro](docs/sddm-Dark.png) |
| ![Inicio claro](plasma/look-and-feel/org.minibota.beryllium.light/contents/previews/splash.png) | ![Inicio oscuro](plasma/look-and-feel/org.minibota.beryllium.dark/contents/previews/splash.png) |

La primera fila combina la decoración, un menú real de Qt 6 y controles de Plasma sobre un escritorio ilustrativo. Los mensajes, los niveles de audio y los archivos son ejemplos. Se muestran varias ventanas emergentes a la vez para poder compararlas. Las otras filas muestran el QML de SDDM con datos ficticios y la pantalla de carga de Plasma.

## Instalar en Fedora KDE

Para una instalación convencional con RPM, Plasma 6.3 o posterior y KDecoration3, prepara la compilación una vez. Los temas usan Breeze como base, Qt Quick Controls 6 para SDDM y las utilidades de Plasma para aplicar los cambios. La instalación de los módulos del sistema no está adaptada a sistemas con `/usr` de solo lectura.

```bash
sudo dnf install gcc-c++ cmake make extra-cmake-modules qt6-qtbase-devel kf6-kcoreaddons-devel kdecoration-devel
```

Desde la carpeta del proyecto en tu sesión de Plasma, como usuario normal, ejecuta

```bash
python3 install.py --apply --login auto
```

El instalador compila la decoración de KWin y el estilo de aplicaciones de Qt 6 en un directorio temporal e instala ambas variantes. Solicita `sudo` para colocar esos dos módulos y, si usas `--login`, los recursos del gestor de acceso. **No ejecutes Python con sudo.** El resto va en tu cuenta. Reabre las aplicaciones para que carguen el estilo de menús. Para comprobar también los iconos, el cursor y la pantalla de carga, cierra sesión y vuelve a entrar.

El comando activa Light en el escritorio. Conserva la organización del panel, los widgets y el lanzador existentes. El último paso de la pantalla de acceso es elegir el tema o fondo en Preferencias del sistema. Esto permite probarlo antes de usarlo con otras cuentas.

| Operación | Orden |
| --- | --- |
| Ver las acciones sin instalar | `python3 install.py --dry-run --apply --login auto` |
| Instalar ambas variantes sin activarlas ni preparar el acceso | `python3 install.py` |
| Empezar en Dark | `python3 install.py Dark --apply` |
| Probar los recursos de usuario sin compilar ni usar sudo | `python3 install.py --skip-plugins --apply` |
| Aplicar el escritorio conservando los fondos actuales | `python3 install.py --apply --keep-wallpaper` |
| Preparar los recursos de los dos gestores y activar Light | `python3 install.py --apply --login both` |
| Cambiar de variante sin recompilar | `python3 install.py --switch Dark` o `python3 install.py --switch Light` |
| Cambiar el estilo dejando el fondo actual | `python3 install.py --switch Dark --keep-wallpaper` |
| Recuperar las preferencias anteriores | `python3 install.py --restore` |

Los temas globales aparecen en Preferencias del sistema. Para poder revertir los cambios con el instalador, haz la primera activación con `--apply`. La opción `--skip-plugins` conserva la decoración en uso y el estilo de aplicaciones. En ese caso usa `--switch` para cambiar de variante. Los ajustes globales de Preferencias del sistema hacen referencia a los dos módulos nativos.

## Pantalla de acceso

`--login auto` identifica el gestor por el enlace `/etc/systemd/system/display-manager.service`. Si no puede identificarlo, omite esa parte. También puedes indicar `--login sddm`, `--login plasmalogin` o `--login both`. Ninguna opción instala ni cambia el servicio del gestor, la sesión predeterminada, el inicio automático o la configuración de autenticación.

- **SDDM con Qt 6.** Elige Beryllium Light o Dark en el módulo de SDDM de Preferencias del sistema. El formulario incluye usuario, contraseña, aviso de bloqueo de mayúsculas, sesión, distribución de teclado y acciones de energía según las capacidades del equipo. Los recursos se instalan en `/usr/share/sddm/themes/BerylliumLight` y `BerylliumDark`. Prueba la interfaz con datos ficticios antes de seleccionarla. Si tu acceso requiere un flujo especial, por ejemplo varias preguntas de autenticación, conserva el formulario habitual hasta comprobar la compatibilidad.
- **Plasma Login Manager.** Conserva el formulario de KDE. Busca la sección de inicio de sesión y elige una de las imágenes **Beryllium · Folds**. Se instalan en `/usr/share/wallpapers`. Consulta la [guía de Plasma Login](plasmalogin/README.md) para localizar las imágenes y los ejemplos de configuración.
- **Pantalla de bloqueo.** Es una preferencia independiente. Puedes elegir el mismo fondo en la configuración de bloqueo. El instalador deja intactas la política de bloqueo y la interfaz de desbloqueo.

Si el ejecutable de tu distribución se llama `sddm-greeter-qt6`, puedes probar Light en una ventana con

```bash
sddm-greeter-qt6 --test-mode --theme /usr/share/sddm/themes/BerylliumLight
```

## Novedades de la versión 0.4.0

![Iconos grandes y compactos en Light y Dark](docs/apps-preview.png)

- **Aplicaciones.** 24 diseños SVG para 66 nombres de iconos, incluidas variantes de nombres de distribución y Flatpak. Hasta 24 px se usa una versión compacta. El resto de los iconos se obtiene de Breeze. Algunos navegadores, aplicaciones web y paquetes aislados utilizan una ruta propia. Si Google Chat conserva su icono, puedes asignarle `google-chat` desde el editor de aplicaciones de KDE.
- **Notificaciones.** Cabecera con un borde amarillo, acciones con estados de foco y nuevos iconos de aviso leído, pendiente y no molestar. El contenido, los botones disponibles, la duración y la ubicación dependen de la aplicación y las preferencias de Plasma.
- **Menús.** El módulo `berylliumstyle.so` dibuja los menús emergentes de Qt Widgets 6 sobre Breeze, con Fusion como alternativa. Conserva la gestión de atajos, acciones, navegación y accesibilidad de Qt. Los componentes de Plasma usan los recursos SVG del escritorio. Las aplicaciones GTK o con menús propios pueden conservar su interfaz. Si quieres desactivar solo este cambio en las aplicaciones Qt, elige Breeze en Estilo de las aplicaciones y vuelve a abrirlas.
- **Audio.** El mezclador de Plasma conserva sus dispositivos, aplicaciones, funciones de silencio y medición de nivel. Los deslizadores usan tiradores amarillos, pistas azules y estados de foco y paso del puntero. Los iconos de volumen y de sensibilidad del micrófono incluyen estados de silencio, niveles y avisos. Estos recursos se comparten con otros controles de Plasma. El instalador conserva la configuración y los niveles de audio existentes.

## Otros componentes

- **Ventanas.** Un solo módulo C++20 y Qt 6 adapta la pestaña a la paleta de la ventana. Cerrar a la izquierda y maximizar o restaurar a la derecha. Si la aplicación no admite una acción se oculta su botón. El menú de KWin conserva las demás acciones. Los títulos largos se abrevian en el centro. Al maximizar o sin transparencia la pestaña se extiende a todo el ancho. La zona transparente sigue formando parte del marco rectangular y puede interceptar el ratón. Las aplicaciones que dibujan su propia cabecera pueden conservarla.
- **Panel y tareas.** Fondos para paneles, diálogos, ayudas y nueve estados del gestor de tareas. En Dark una línea amarilla identifica el foco y mantiene legible el texto claro. Los avisos de atención y el progreso tienen estilos propios. Las insignias, el indicador de audio y los controles de entrada y salida dependen de los widgets nativos y de las señales de cada aplicación. Para ver texto junto al icono usa el gestor de tareas con etiquetas. No se modifica la distribución del escritorio.
- **Carpetas.** 19 diseños SVG con 48 nombres por variante. Las barras laterales usan símbolos pequeños y las vistas grandes muestran las carpetas azules. Para personalizar la carpeta de proyectos puedes seleccionar el icono `folder-development` en Dolphin.
- **Cursores.** 34 formas, 95 alias, 11 tamaños Xcursor entre 16 y 96 px y fuentes SVG escalables. Espera y progreso incluyen animación. Se crea un enlace en `~/.icons/BerylliumCursors` para las aplicaciones que consultan esa ruta.
- **Fondos y arranque.** Dos imágenes originales de pliegues azules, ampliadas desde 1672 × 941 a 3840 × 2160. La pantalla de carga de Plasma muestra las etapas de inicio de la sesión. El cambio de fondo solo afecta a escritorios de imagen fija que Plasma expone a través de D-Bus. Puede abarcar varias pantallas y actividades. Las presentaciones y otros complementos de fondo se conservan.
- **Konsole, Firefox y Chrome.** Se instalan las dos paletas de terminal y los recursos de navegadores. La elección de cada perfil sigue siendo manual. Consulta [cómo activarlos y las limitaciones de firma](LEEME.md).

[Galería de iconos](docs/icons-preview.png) · [Cursores](docs/cursors-preview.png) · [Estados de la barra de tareas](docs/frames.png) · [Ventanas](docs/preview.png)

Para limitar el ancho de las pestañas en píxeles lógicos, añade este grupo a `~/.config/berylliumrc` y vuelve a abrir las ventanas. El valor predeterminado es 460 y el intervalo admitido va de 160 a 1200.

```ini
[Decoration]
MaxTabWidth=380
```

## Actualizar y volver atrás

Para actualizar desde 0.3.0 ejecuta el mismo comando de instalación. El instalador verifica los archivos antiguos con el catálogo de huellas de `beryllium/previous.json` y reemplaza los originales conocidos. Reutiliza los archivos idénticos y se detiene ante personalizaciones. Esta versión conserva la decoración 0.2.0 y añade el módulo de menús. Si detecta un binario distinto, revisa la ruta indicada y usa `python3 install.py --replace-plugins --apply` para autorizar su sustitución. Los parámetros anteriores `--skip-decoration` y `--replace-decoration` se conservan por compatibilidad.

Antes de la primera activación se guardan las preferencias que se van a modificar en `$XDG_STATE_HOME/beryllium/appearance.json` y, cuando se cambia el fondo, en `wallpapers.json`. La ruta por defecto es `~/.local/state/beryllium/`. Se guarda el nombre del esquema de color, sin copiar cada ajuste de color individual. Si faltaba un esquema explícito, se recupera Breeze Light.

`--restore` repone las claves guardadas y conserva los archivos instalados. Si faltan pantallas, la copia de los fondos pendientes se mantiene para repetir la operación cuando vuelvan a estar disponibles. Los cambios manuales del acceso, del bloqueo y de los perfiles de las aplicaciones se revierten desde sus respectivas preferencias.

Para volver a seleccionar Breeze desde una consola de texto de tu cuenta antes de iniciar una nueva sesión, puedes usar estas órdenes.

```bash
kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key library org.kde.breeze
kwriteconfig6 --file kdeglobals --group KDE --key widgetStyle Breeze
```

Antes de retirar los módulos, deja de usarlos, comprueba si otros usuarios los utilizan y cierra sesión. Retira únicamente `org.minibota.beryllium.so` y `berylliumstyle.so` de las rutas que imprimió el instalador. Antes de quitar recursos de acceso selecciona otro tema o fondo.

## Desarrollo

Consulta las [pruebas y los generadores de recursos](docs/TESTS.md) y el [renderizador de vistas previas](tools/preview/README.md). La validación en este paquete se hizo en Debian 13 con Qt 6.8.2, fuera de una sesión interactiva de Fedora.
