# Renderizar Light y Dark con Qt 6 y Plasma 6

Desde la raíz del proyecto, con los paquetes de desarrollo descritos en el README, instala también los complementos SVG y JPEG de Qt, las herramientas de pruebas QML de Qt 6, Plasma Components 3, KSvg y la fuente Noto Sans. Estas órdenes generan composiciones de muestra sin instalar los módulos ni modificar la configuración de la sesión.

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=/usr
cmake --build build --parallel 2 --target berylliumstyle
cmake -S tools/preview -B build-preview
cmake --build build-preview --parallel 2
sh tools/preview/panels/render.sh build-preview
QT_QPA_PLATFORM=offscreen ./build-preview/beryllium-preview build-preview build
QT_QPA_PLATFORM=offscreen ./build-preview/beryllium-preview build-preview build --apps
QT_QPA_PLATFORM=offscreen ./build-preview/beryllium-preview build-preview build --settings
QT_QPA_PLATFORM=offscreen ./build-preview/beryllium-preview build-preview build --files
```

El primer paso de renderizado ejecuta Qt Quick Test en un perfil temporal por variante. Las imágenes de los avisos, la bandeja y el mezclador utilizan marcos KSvg y controles reales de Plasma, con posiciones y datos de muestra. El segundo paso compone la ventana de Dolphin con el código de decoración y los controles de selección del estilo Qt. Compone los paneles superior e inferior con Dolphin y una terminal de ejemplo. Las vistas QML de Workspaces y Pulse se alimentan de datos ficticios, sin consultar los escritorios ni los discos del usuario. La muestra de Preferencias sigue disponible con `--settings` y la vista ampliada de Dolphin con `--files`. Las imágenes de 1536 × 864 quedan en `build-preview/beryl-desktop-Light.png` y `build-preview/beryl-desktop-Dark.png`.

El renderizado también genera `beryl-office.png`. Usa los iconos de aplicaciones, las dos paletas SOC, los PNG de OpenOffice y los botones que `office.py` extrae de la extensión de LibreOffice con Python 3.

La opción `--apps` dibuja un QMenu de Qt 6 con el estilo compilado y muestra Dolphin con el mezclador en los archivos `beryl-apps-Light.png` y `beryl-apps-Dark.png`. Ningún comando sustituye los widgets de la sesión. El comparador de tamaños se genera desde [las pruebas de iconos](../../docs/TESTS.md).

Si tu distribución usa otras rutas, define `QMLTESTRUNNER` para el ejecutable de Qt 6. El renderizador obtiene los iconos del propio repositorio. La traducción de los atajos depende del catálogo `qtbase_es`.
