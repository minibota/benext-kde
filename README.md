# BeNext KDE · 0.8.1

Un escritorio de Plasma 6 inspirado en BeOS. La ventana activa lleva una pestaña amarilla. El azul identifica la selección y las carpetas. El rojo se reserva para tareas que reclaman atención. **Light es la variante inicial. El instalador incluye Light y Dark en la misma operación.**

| Light | Dark |
| --- | --- |
| ![Escritorio claro](plasma/look-and-feel/org.minibota.beryllium.light/contents/previews/preview.png) | ![Escritorio oscuro](plasma/look-and-feel/org.minibota.beryllium.dark/contents/previews/preview.png) |
| ![SDDM claro](docs/sddm-Light.png) | ![SDDM oscuro](docs/sddm-Dark.png) |
| ![Inicio claro](plasma/look-and-feel/org.minibota.beryllium.light/contents/previews/splash.png) | ![Inicio oscuro](plasma/look-and-feel/org.minibota.beryllium.dark/contents/previews/splash.png) |

Light y Dark comparten [una distribución de dos paneles](docs/PANELS.md). Arriba están los escritorios virtuales y el monitor de recursos. Abajo están las ventanas abiertas, la bandeja del sistema, el menú y el reloj. Las imágenes son composiciones de Qt 6 y Plasma con datos ficticios. El mosaico de ventanas es ilustrativo. KWin sigue controlando la posición de las ventanas.

## Actualización desde Beryllium

BeNext KDE es el nuevo nombre de Beryllium KDE. La versión 0.8.1 conserva los identificadores, las rutas de los archivos y las copias de seguridad de las versiones anteriores. El estilo de aplicaciones de Qt y algunos selectores que muestran nombres de archivo pueden seguir indicando `Beryllium`. En Plasma busca **BeNext Light** o **BeNext Dark**.

Si ya usabas 0.8.0, ejecuta `python3 install.py Light --apply --replace-plugins` para actualizar la apariencia sin cambiar tus paneles. Cierra la sesión y vuelve a entrar para que se recarguen los widgets. El instalador conserva los archivos de acceso de sistema anteriores si difieren de los nuevos. Actualiza el escritorio sin `--login` en ese caso.

### Paneles de la versión 0.7.0

Si activaste el panel de 0.7.0 con el instalador, ejecuta primero `python3 install.py --restore-layout` desde la carpeta nueva. Omite este paso si nunca activaste la plantilla anterior.

Para instalar los dos widgets y activar la distribución sin recompilar, abre una terminal en esa misma carpeta dentro de tu sesión de Plasma 6 y ejecuta

```bash
python3 install.py --dry-run --layout
python3 install.py --layout
```

El instalador conserva un panel inferior que ya tenga gestor de tareas y bandeja del sistema. Si el borde superior está ocupado o el panel inferior es incompatible, se detiene antes de crear paneles. Consulta [qué se conserva y cómo deshacer el cambio](docs/PANELS.md).

## Instalación completa

Con las dependencias de compilación instaladas y LibreOffice cerrado, ejecuta

```bash
python3 install.py --dry-run --replace-plugins --apply --layout --office --login auto
python3 install.py --replace-plugins --apply --layout --office --login auto
```

El segundo comando activa Light, deja Dark disponible, actualiza los módulos nativos de BeNext, aplica la distribución e intenta registrar la extensión de LibreOffice. Omite `--layout` para conservar tus paneles u omite `--office` para aplazar el registro de la extensión. En ambos casos se instalan los recursos.

## Instalar en Fedora KDE

Para una instalación convencional con RPM, Plasma 6.3 o posterior y KDecoration3, prepara la compilación una vez. Los temas usan Breeze como base, Qt Quick Controls 6 para SDDM y las utilidades de Plasma para aplicar los cambios. La instalación de los módulos del sistema no está adaptada a sistemas con `/usr` de solo lectura.

```bash
sudo dnf install gcc-c++ cmake make extra-cmake-modules qt6-qtbase-devel kf6-kcoreaddons-devel kdecoration-devel libksysguard ksystemstats glib2
```

Desde la carpeta del proyecto en tu sesión de Plasma, como usuario normal, ejecuta

```bash
python3 install.py --apply --login auto
```

El instalador compila la decoración de KWin y el estilo de aplicaciones de Qt 6 en un directorio temporal e instala ambas variantes. Solicita `sudo` para colocar esos dos módulos y, si usas `--login`, los recursos del gestor de acceso. **No ejecutes Python con sudo.** El resto va en tu cuenta. Reabre las aplicaciones para que carguen el estilo de menús. Para comprobar también los iconos, el cursor y la pantalla de carga, cierra sesión y vuelve a entrar.

El comando activa Light en el escritorio. Conserva la organización del panel, los widgets y el lanzador existentes. El último paso de la pantalla de acceso es elegir el tema o fondo en Preferencias del sistema. Esto permite probarlo antes de usarlo con otras cuentas.

| Operación | Orden |
| --- | --- |
| Instalar y activar solo la plantilla de panel | `python3 install.py --layout` |
| Recuperar solo el panel anterior | `python3 install.py --restore-layout` |
| Instalar solo los recursos de ofimática e intentar el registro en LibreOffice | `python3 install.py --office` |
| Comprobar qué lanzadores tienen icono propio sin instalar | `python3 install.py --audit-icons` |
| Instalar o actualizar solo los iconos de Light y Dark | `python3 install.py --icons-only` |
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

- **SDDM con Qt 6.** Elige BeNext Light o Dark en el módulo de SDDM de Preferencias del sistema. El formulario incluye usuario, contraseña, aviso de bloqueo de mayúsculas, sesión, distribución de teclado y acciones de energía según las capacidades del equipo. Los recursos se instalan en `/usr/share/sddm/themes/BerylliumLight` y `BerylliumDark`. Prueba la interfaz con datos ficticios antes de seleccionarla. Si tu acceso requiere un flujo especial, por ejemplo varias preguntas de autenticación, conserva el formulario habitual hasta comprobar la compatibilidad.
- **Plasma Login Manager.** Conserva el formulario de KDE. Busca la sección de inicio de sesión y elige una de las imágenes **BeNext Light · Folds** o **BeNext Dark · Folds**. Se instalan en `/usr/share/wallpapers`. Consulta la [guía de Plasma Login](plasmalogin/README.md) para localizar las imágenes y los ejemplos de configuración.
- **Pantalla de bloqueo.** Es una preferencia independiente. Puedes elegir el mismo fondo en la configuración de bloqueo. El instalador deja intactas la política de bloqueo y la interfaz de desbloqueo.

Si el ejecutable de tu distribución se llama `sddm-greeter-qt6`, puedes probar Light en una ventana con

```bash
sddm-greeter-qt6 --test-mode --theme /usr/share/sddm/themes/BerylliumLight
```

## Distribución de escritorio

### Panel superior de 40 px

[Workspaces](docs/WORKSPACES.md) muestra los números y nombres de los escritorios de KWin. La pestaña amarilla indica el escritorio activo y el punto rojo señala una ventana que pide atención. El menú contextual permite mostrar solo los números. Cada usuario elige los nombres en su sesión. La plantilla no incluye listas personales.

[Pulse](docs/PULSE.md) muestra la carga de CPU, la memoria y el espacio disponible en el volumen con menor porcentaje libre. Avisa cuando queda menos del 10 %. Al desplegarlo se ven los demás volúmenes, el tráfico de disco y la temperatura si están disponibles. Necesita KSystemStats y el módulo QML de sensores de KSysGuard. Workspaces utiliza los componentes de Plasma y KWin. Para aplicar la distribución desde el instalador hace falta `gdbus`.

### Panel inferior de 54 px

En un panel nuevo, Kickoff y las tareas con título ocupan el lado izquierdo. La bandeja y el reloj quedan a la derecha. Las tareas se filtran por escritorio. Un panel inferior reutilizado conserva su aspecto y sus filtros. **La casilla de distribución del escritorio en el diálogo nativo de KDE puede reinicializar tu escritorio.** Para conservar tus paneles durante un cambio de tema déjala desmarcada.

## Aplicaciones

### Dolphin

El estilo Qt 6 dibuja una franja amarilla lateral sobre la selección azul y un contorno suave al pasar el puntero. Los botones de icono de la barra tienen estados de pulsación, paso del puntero y opción activa. Los botones con menús y el foco de teclado mantienen el dibujo del estilo base. El diseño de las barras y la vista de archivos siguen bajo el control de Dolphin. Las acciones nuevas incluyen vista dividida, agrupación y navegación.

Hay 28 carpetas nuevas y 25 emblemas. Para cambiar el icono de una carpeta concreta, abre **Propiedades**, pulsa el icono de la carpeta y busca, por ejemplo, `folder-database`, `folder-git`, `folder-nextcloud` o `folder-docker`. Los dibujos de los directorios de ejemplo no se asignan por nombre ni modifican tus archivos.

Los emblemas de archivos compartidos, enlaces y permisos dependen de KIO. Para los estados de Git instala el complemento Git de Dolphin de tu distribución y actívalo en **Configurar Dolphin → Menú contextual** si aún no está habilitado. Un proveedor de sincronización debe comunicar sus estados y solicitar nombres del tema para que aparezcan los emblemas. Los complementos que usan dibujos privados pueden mantener su aspecto. El instalador no activa servicios externos.

### LibreOffice y Apache OpenOffice

![Iconos, barras de herramientas y paletas de ofimática en ambas variantes](docs/office-preview.png)

La [guía de ofimática](office/README.md) explica cómo elegir los colores y los iconos en cada aplicación. LibreOffice 25.2 o posterior recibe una extensión de usuario con dos temas de iconos y dos esquemas de apariencia. Comprueba los selectores de apariencia e iconos después de reiniciar la aplicación. En Apache OpenOffice importa manualmente los botones PNG y la paleta SOC. Las 40 muestras de cada paleta están disponibles en los dos formatos de instalación. Se conservan el contenido y los estilos de los documentos.

### Bandeja del sistema

![Bandeja, conectividad, batería y Preferencias en Light y Dark](docs/tray-preview.png)

Los símbolos de la bandeja usan extremos y uniones redondeados. Las líneas principales tienen unos 2,3 puntos en una cuadrícula de 24. Los SVG compactos refuerzan el trazo hasta 18 px y los normales se usan a partir de 19 px. El nombre del icono y su escala determinan qué archivo solicita el sistema.

La bandeja incluye avisos, audio, privacidad, reproducción, portapapeles, medios extraíbles, KDE Connect, actualizaciones y dispositivos de entrada. Las redes incluyen Wi-Fi, Ethernet, Bluetooth, VPN, modo avión y red móvil. Para la batería se combinan once niveles, dos estados de carga y cuatro opciones de perfil, incluida la vista sin indicador de perfil. El color refuerza el significado de formas como el rayo de carga, la hoja de ahorro o el candado de red. Los iconos de pantalla incluyen brillo y luz nocturna.

Los 67 dibujos de Preferencias completan los 72 nombres observados en una muestra de 24 categorías y 69 módulos de Plasma 6.3. La disponibilidad de cada módulo depende de la distribución y la versión de Plasma. Una aplicación que envíe su propio mapa de bits a la bandeja puede conservar ese dibujo.

### Catálogo de iconos

![Iconos grandes y compactos en Light y Dark](docs/apps-preview.png)

Cada variante incluye 945 diseños, incluidos los diferentes estados de un mismo indicador. Los nombres adicionales permiten encontrar un mismo dibujo en distintas distribuciones, lanzadores, paquetes Flatpak y contextos de Qt. La galería distingue las versiones direccionales. Los tamaños y las variantes de color se cuentan una sola vez.

| Familia | Diseños | Nombres por variante |
| --- | ---: | ---: |
| Aplicaciones | 147 | 477 |
| Acciones | 224 | 906 |
| Dispositivos | 27 | 86 |
| Tipos de archivo | 68 | 281 |
| Carpetas y lugares | 47 | 100 |
| Emblemas | 25 | 36 |
| Preferencias | 67 | 154 |
| Bandeja y estados | 79 | 226 |
| Conectividad | 153 | 440 |
| Energía y pantalla | 108 | 303 |
| **Total** | **945** | **3.009** |

Las aplicaciones incluyen Edge, ChatGPT, Vivaldi, Opera, Brave, Obsidian, Google Chat y 19 productos de JetBrains. La colección incluye también navegadores, editores, asistentes de IA, bases de datos, terminales y herramientas de KDE. Para aplicaciones, preferencias, dispositivos y tipos de archivo hay dibujos compactos hasta 24 px y detallados a partir de 25 px. Las acciones usan símbolos adaptables al color del texto. Breeze y hicolor siguen disponibles para nombres que falten.

### Detectar iconos pendientes

`python3 install.py --audit-icons` compara los nombres de los lanzadores de tu perfil, del sistema, de Flatpak y de Snap con ambas colecciones. Funciona incluso antes de instalar el tema. El informe local señala las rutas fijas y los nombres ausentes. Cuando reconoce una aplicación propone el nombre de un icono disponible. No ejecuta ni reescribe los lanzadores. Es una estimación basada en sus archivos `.desktop`. Los iconos incrustados en las aplicaciones y los que una ventana publica durante la ejecución pueden diferir.

Si un IDE instalado por Toolbox o una aplicación web conserva su icono, abre el editor de aplicaciones de KDE y en el selector de iconos del lanzador elige el nombre sugerido. Por ejemplo, `jetbrains-idea`, `jetbrains-pycharm`, `chatgpt` o `google-chat`. Para explorar la bandeja, ver tamaños de 16, 22, 24 o 64 px y descargar los SVG por variante, genera y abre la galería local en tu navegador.

```bash
python3 tools/icons/catalog.py iconos.html
```

### Integración con Plasma

- **Notificaciones.** Cabecera con un borde amarillo, acciones con estados de foco y nuevos iconos de aviso leído, pendiente y no molestar. El contenido, los botones disponibles, la duración y la ubicación dependen de la aplicación y las preferencias de Plasma.
- **Menús.** El módulo `berylliumstyle.so` dibuja los menús emergentes de Qt Widgets 6 sobre Breeze, con Fusion como alternativa. Conserva la gestión de atajos, acciones, navegación y accesibilidad de Qt. Los componentes de Plasma usan los recursos SVG del escritorio. Las aplicaciones GTK o con menús propios pueden conservar su interfaz. Si quieres desactivar solo este cambio en las aplicaciones Qt, elige Breeze en Estilo de las aplicaciones y vuelve a abrirlas.
- **Audio.** El mezclador de Plasma conserva sus dispositivos, aplicaciones, funciones de silencio y medición de nivel. Los deslizadores usan tiradores amarillos, pistas azules y estados de foco y paso del puntero. Los iconos de volumen y de sensibilidad del micrófono incluyen estados de silencio, niveles y avisos. Estos recursos se comparten con otros controles de Plasma. El instalador conserva la configuración y los niveles de audio existentes.

## Otros componentes

- **Ventanas.** Un solo módulo C++20 y Qt 6 adapta la pestaña a la paleta de la ventana. Cerrar a la izquierda y maximizar o restaurar a la derecha. Si la aplicación no admite una acción se oculta su botón. El menú de KWin conserva las demás acciones. Los títulos largos se abrevian en el centro. Al maximizar o sin transparencia la pestaña se extiende a todo el ancho. La zona transparente sigue formando parte del marco rectangular y puede interceptar el ratón. Las aplicaciones que dibujan su propia cabecera pueden conservarla.
- **Panel y tareas.** Fondos para paneles, diálogos, ayudas y nueve estados del gestor de tareas. En Dark una línea amarilla identifica el foco y mantiene legible el texto claro. Los avisos de atención y el progreso tienen estilos propios. Las insignias, el indicador de audio y los controles de entrada y salida dependen de los widgets nativos y de las señales de cada aplicación. La plantilla opcional incluye el gestor de tareas con etiquetas.
- **Carpetas.** 47 diseños SVG con 100 nombres por variante. Las barras laterales usan símbolos pequeños y las vistas grandes muestran las carpetas azules. Para personalizar la carpeta de proyectos puedes seleccionar el icono `folder-development` en Dolphin.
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

Para actualizar los iconos desde 0.3.0, 0.4.0, 0.5.0 o 0.6.0, ejecuta `python3 install.py --icons-only` sin sudo. Esta opción mantiene los cursores, el estilo, el resto del escritorio y la variante activa. Si todavía no usas BeNext, elige el tema de iconos en Preferencias del sistema después de instalarlo. Cierra y vuelve a abrir las aplicaciones si los iconos no se actualizan de inmediato.

Para actualizar el tema completo ejecuta el comando de instalación habitual. El instalador verifica los archivos antiguos con el catálogo de huellas de `beryllium/previous.json` y reemplaza los originales conocidos. Reutiliza los archivos idénticos y se detiene ante personalizaciones. El estilo Qt se actualiza en esta versión para incluir las mejoras de Dolphin. Si detecta un binario distinto, revisa la ruta indicada y usa `python3 install.py --replace-plugins --apply` para autorizar su sustitución. Los parámetros anteriores `--skip-decoration` y `--replace-decoration` se conservan por compatibilidad.

Antes de la primera activación se guardan las preferencias que se van a modificar en `$XDG_STATE_HOME/beryllium/appearance.json` y, cuando se cambia el fondo, en `wallpapers.json`. La ruta por defecto es `~/.local/state/beryllium/`. Se guarda el nombre del esquema de color, sin copiar cada ajuste de color individual. Si faltaba un esquema explícito, se recupera Breeze Light.

`--restore` restaura los paneles si existe `panels.json`, repone las claves guardadas y conserva los archivos instalados. Si faltan pantallas, la copia de los fondos pendientes se mantiene para repetir la operación cuando vuelvan a estar disponibles. Los cambios manuales del acceso, del bloqueo y de los perfiles de las aplicaciones se revierten desde sus respectivas preferencias.

Para volver a seleccionar Breeze desde una consola de texto de tu cuenta antes de iniciar una nueva sesión, puedes usar estas órdenes.

```bash
kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key library org.kde.breeze
kwriteconfig6 --file kdeglobals --group KDE --key widgetStyle Breeze
```

Antes de retirar los módulos, deja de usarlos, comprueba si otros usuarios los utilizan y cierra sesión. Retira únicamente `org.minibota.beryllium.so` y `berylliumstyle.so` de las rutas que imprimió el instalador. Antes de quitar recursos de acceso selecciona otro tema o fondo.

## Complementos

[Los widgets de Plasma](docs/WIDGETS.md) se pueden usar también por separado. Ambos se instalan con las dos variantes y conservan el lanzador de KDE.

## Desarrollo

Consulta las [pruebas y los generadores de recursos](docs/TESTS.md) y el [renderizador de vistas previas](tools/preview/README.md). La validación en este paquete se hizo en Debian 13 con Qt 6.8.2, fuera de una sesión interactiva de Fedora.
