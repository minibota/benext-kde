# Pruebas y regeneración

En Debian 13 la decoración requiere build-essential, cmake, extra-cmake-modules, qt6-base-dev, qt6-qpa-plugins, libkf6coreaddons-dev y libkdecorations3-dev. Para probar los marcos de Plasma instala también los paquetes de desarrollo de KF6 Config y KF6 Svg. Los temas ya incluyen los recursos compilados. Los generadores son opcionales.

Desde la raíz del proyecto ejecuta

```bash
python3 -B -m unittest discover -s tests -v
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=/usr
cmake --build build --parallel 2
ctest --test-dir build --output-on-failure
cmake -S tests/frames -B build-frames
cmake --build build-frames
ctest --test-dir build-frames --output-on-failure
cmake -S tools/icons -B build-icons
cmake --build build-icons
ctest --test-dir build-icons --output-on-failure
sh tests/volume/run.sh
sh tests/pulse/run.sh --sensors
QT_QPA_PLATFORM=offscreen QT_QUICK_BACKEND=software qmltestrunner -input tests/workspaces
```

El test de decoración genera `build/preview.png`. Comprueba anchos y escalas entre 100 y 200 %. Si está disponible la API privada de KDecoration3, también carga el módulo mediante KPluginFactory con un compositor simulado. La comprobación de KSvg genera `build-frames/preview.png`. Abarca 430 combinaciones de marcos a cinco escalas y 720 comprobaciones de bordes con medidas adicionales. El indicador SVG `hint-stretch-borders` evita que se repita un píxel por fuera del borde en escalas fraccionarias.

La prueba de menús carga el complemento a través de QStyleFactory y comprueba la selección y la navegación con teclado en ambos sentidos de escritura. La prueba de iconos limita la búsqueda a las dos carpetas del proyecto. Comprueba los 3.009 nombres en cada variante a diez tamaños de 16 a 256 px, para un total de 60.180 renderizados. Comprueba que cada icono se resuelva con su nombre exacto, tenga el tamaño solicitado, contenga píxeles visibles y pertenezca a una sola familia. La prueba de controles valida 330 marcos y 80 elementos de deslizadores. La prueba de volumen utiliza dos instancias de Plasma Components 3 con niveles simulados. Comprueba los extremos, la interacción con ratón y teclado, los estados desactivados y la independencia de los dos controles. Requiere qmltestrunner de Qt 6, los módulos QML de Plasma, Kirigami y KSvg. Para elegir el ejecutable, define la variable `QMLTESTRUNNER`.

La prueba `tray-icons` genera `build-icons/tray-preview.png`. Compara, píxel a píxel, la carga por nombre en Qt con la carga directa de los SVG esperados en ambos temas para los 969 nombres de estado a 16, 22 y 24 px. En los 30 ejemplos de la lámina también comprueba las dimensiones y la presencia de píxeles suavizados a 125 %, 150 % y 200 %. La inspección visual sigue siendo necesaria para valorar la legibilidad.

El inventario de categorías y módulos en `tests/test_settings.py` corresponde a Plasma 6.3 de Debian. Las familias de nombres de `tests/test_network.py` y `tests/test_power.py` se contrastaron con Plasma NM, BlueDevil y WorkspaceComponents.BatteryIcon. La prueba de perfil local de batería usa datos de ejemplo. No requiere un portátil conectado.

Para los componentes QML de SDDM y del arranque se necesitan Qt Quick, Controls Basic, Layouts y QtTest de Qt 6. Usa el ejecutable de Qt 6 correspondiente a tu distribución. Ejecuta las pruebas desde una carpeta de salida para guardar allí los PNG de prueba.

```bash
repo="$PWD"
mkdir -p build-qml
cd build-qml
export QT_QPA_PLATFORM=offscreen QT_QUICK_BACKEND=software
qmltestrunner -input "$repo/tests/sddm"
qmltestrunner -input "$repo/tests/splash"
cd "$repo"
```

La prueba de SDDM usa datos y señales simulados. También se cargaron los dos temas preparados por el instalador en `sddm-greeter-qt6 --test-mode`. La autenticación real, las acciones de energía y el inicio de sesión en Plasma Login quedan pendientes de validación en el equipo de destino. No se proporcionaron credenciales reales.

Se comprobó la detección de los paquetes y el ciclo de activación en un perfil temporal con las utilidades de Plasma. Se probó la actualización desde 0.3.0, 0.4.0, 0.5.0, 0.6.0 y 0.7.0 con archivos de usuario reales en un perfil temporal y los destinos del sistema redirigidos a una carpeta temporal. Se comprobó el cambio a Dark, la vuelta a Light y la restauración de Breeze. Las pruebas sin pantalla de la ventana de notificaciones y el deslizador de plasma-pa verificaron la carga del estilo. Queda por probar el flujo en vivo de D-Bus, el audio físico, las insignias y las sombras bajo KWin en el equipo de destino.

El cambio de imágenes se probó con escritorios simulados, Qt QJSEngine y serialización de mensajes D-Bus, sin una sesión de Plasma activa.

La prueba de `--icons-only` comprueba que la instalación se limita a los dos temas de iconos, evita la compilación y deja la segunda pasada sin cambios. Las pruebas de `--audit-icons` cubren identificadores generados, rutas fijas, prioridad de las entradas de usuario y lanzadores ocultos. La galería se prueba contra los SVG instalables de ambos temas, incluidos los alias. Para comprobarla manualmente, busca un nombre alternativo, cambia de tamaño y de variante y pulsa el icono para comparar los dos dibujos o descargar uno.

## Pruebas de Dolphin, panel y ofimática

El test `dolphin` ejercita el módulo real con opciones de selección, botones de barra de herramientas, ambos sentidos de escritura y las dos paletas. Se comprobó por separado el complemento Git de Dolphin 25.04.3 sobre un repositorio temporal con un archivo nuevo preparado, otro modificado sin preparar, uno sin seguimiento y otro limpio. La vista completa de KIO y la sincronización en línea requieren una sesión de escritorio.

Las pruebas de panel usan una API simulada de Plasma. Instala Node.js para ejecutar los casos de JavaScript en la batería de Python. La plantilla se comprobó con los metadatos de los ocho componentes, con `kpackagetool6 -t Plasma/LayoutTemplate -l` y con `kpackagetool6 -t Plasma/Applet -l`. Para la prueba `--sensors` instala las [dependencias de Pulse](PULSE.md). Las pruebas de QML utilizan datos de muestra para los escritorios, las ventanas que solicitan atención y las lecturas de sensores.

En una sesión real comprueba ambos bordes, la creación y el cambio de escritorio, el aviso de atención y la lectura de KSystemStats. Prueba también la restauración y comprueba que un panel inferior reutilizado mantiene sus ajustes. Consulta [cómo restaurar la distribución](PANELS.md).

En LibreOffice 25.2.3 se verificaron el registro con `unopkg`, las rutas de iconos y paletas y los dos esquemas de color con UNO. También se compararon los 1.542 iconos recuperados mediante las API de LibreOffice con los PNG de la extensión, píxel a píxel. Las pruebas del paquete verifican los tamaños y los nombres de las órdenes. El registro no se pudo confirmar con una compilación de desarrollo de LibreOffice 26.8 sin interfaz gráfica. La prueba de Apache OpenOffice se limita a los recursos. Queda por comprobar la personalización en las barras reales de ambas suites.

## Generar los recursos desde sus fuentes

- `python3 tools/icons/generate.py` vuelve a crear los SVG de aplicaciones, preferencias, acciones, dispositivos, tipos de archivo, emblemas y carpetas.
- `python3 tools/office/generate.py` requiere `rsvg-convert` y reconstruye la extensión, las paletas y las dos series de PNG.
- `python3 tools/status/generate.py` genera los SVG compactos y normales de la bandeja, la red, la energía y el lanzador.
- `python3 tools/icons/catalog.py iconos.html` crea el catálogo local completo con la biblioteca estándar de Python. El fichero resultante funciona sin conexión.
- `python3 tools/cursors/build.py --preview docs/cursors-preview.png` requiere `rsvg-convert` y `xcursorgen`.
- `python3 tools/plasma/generate.py` usa `convert` de ImageMagick para las imágenes de carga y escribe el estilo de Plasma, la configuración de los temas globales y los metadatos de los fondos.
- Sigue [las instrucciones de la vista previa](../tools/preview/README.md) para generar las composiciones de escritorio. Los PNG se distribuyen en `contents/previews/preview.png` de cada tema global junto a una versión JPEG `fullscreenpreview.jpg` y la vista previa del inicio `splash.png`.

## Comprobaciones recomendadas en Fedora KDE

1. Ejecuta la simulación del instalador y comprueba el gestor detectado y la ubicación del módulo.
2. Prueba en una cuenta secundaria con dos pantallas y escalas distintas. Cambia de Light a Dark y vuelve a Light. Revisa foco, título largo, ventanas maximizadas y bordes de la barra de tareas.
3. Reproduce audio, revisa el indicador y los controles de entrada y salida. Prueba una aplicación que solicite atención y comprueba si expone el contador de mensajes.
4. Si usas SDDM, abre su modo de prueba con datos ficticios y confirma que se cargan la sesión y la distribución de teclado correctas. Comprueba el fondo en el gestor de acceso que uses.
5. Ejecuta `python3 install.py --restore` y comprueba las preferencias y fondos de cada pantalla.

## Cambio de nombre en 0.8.1

Se comprobó la actualización desde 0.8.0 en un perfil temporal con `--skip-plugins` y una segunda instalación sin cambios. También se renderizaron de nuevo las vistas de inicio de sesión, carga, iconos y ofimática. El nombre visible es BeNext. Se conservaron las rutas del sistema y los identificadores de los temas para que Plasma pueda reconocer las preferencias existentes.
