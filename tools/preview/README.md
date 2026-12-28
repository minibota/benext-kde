# Renderizar Light y Dark con Qt 6 y Plasma 6

Desde la raíz del proyecto, con los paquetes de desarrollo descritos en el README, instala también los complementos SVG y JPEG de Qt, las herramientas de pruebas QML de Qt 6, Plasma Components 3, KSvg, los iconos Breeze y la fuente Noto Sans. Estas órdenes generan composiciones de muestra sin instalar los módulos ni modificar la configuración de la sesión.

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=/usr
cmake --build build --parallel 2 --target berylliumstyle
cmake -S tools/preview -B build-preview
cmake --build build-preview --parallel 2
sh tools/preview/panels/render.sh build-preview
QT_QPA_PLATFORM=offscreen ./build-preview/beryllium-preview build-preview build
```

El primer paso de renderizado ejecuta Qt Quick Test en un perfil temporal por variante. Las imágenes de los avisos y el mezclador utilizan marcos KSvg y controles reales de Plasma, con posiciones y datos de muestra. El segundo paso carga el estilo compilado a través de QStyleFactory, dibuja un QMenu, compone la ventana de Dolphin con el código de decoración y añade el panel ilustrativo. Las imágenes de 1536 × 864 quedan en `build-preview/beryl-desktop-Light.png` y `build-preview/beryl-desktop-Dark.png`.

Si tu distribución usa otras rutas, define `QMLTESTRUNNER` para el ejecutable de Qt 6 y `BREEZE_ICONS_ROOT` para la carpeta que contiene los temas de iconos `breeze` y `breeze-dark`. La traducción de los atajos depende del catálogo `qtbase_es`.
