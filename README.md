# Beryllium KDE

Decoración de ventanas para Plasma 6 con pestañas compactas inspiradas en BeOS. Un único módulo C++20 y Qt 6 dibuja Light y Dark según la paleta de cada ventana.

![Light y Dark, con la pestaña activa arriba y la inactiva debajo](docs/preview.png)

La vista previa la dibuja el mismo código Qt que usa la decoración. El contenido de las ventanas es ilustrativo.

## Instalación en Fedora KDE

Para Fedora KDE con paquetes RPM, Plasma 6.3 o posterior y KDecoration3, instala las dependencias de compilación una vez.

```bash
sudo dnf install gcc-c++ cmake make extra-cmake-modules qt6-qtbase-devel kf6-kcoreaddons-devel kdecoration-devel
```

Desde la raíz del proyecto, en tu sesión de Plasma y como usuario normal, ejecuta

```bash
python3 install.py --apply
```

**Se instalan Light y Dark juntas. Light queda activa.** La compilación se realiza en un directorio temporal. El instalador solicita sudo únicamente para copiar y renombrar el módulo del sistema `org.minibota.beryllium.so` en la carpeta de complementos de Qt 6. La selección de la decoración y las paletas son personales. No ejecutes Python con sudo.

| Operación | Orden |
| --- | --- |
| Simular la instalación y la activación | `python3 install.py --dry-run --apply` |
| Instalar ambas variantes sin activarlas | `python3 install.py` |
| Instalar ambas y empezar en Dark | `python3 install.py Dark --apply` |
| Cambiar a Dark sin recompilar | `python3 install.py --switch Dark` |
| Cambiar a Light sin recompilar | `python3 install.py --switch Light` |
| Instalar solo los recursos de usuario | `python3 install.py --skip-decoration` |
| Actualizar el módulo tras revisar los cambios | `python3 install.py --replace-decoration` |
| Recuperar la paleta y la decoración anteriores | `python3 install.py --restore` |

Las actualizaciones del módulo en uso pueden requerir cerrar sesión y volver a entrar. También puedes elegir Beryllium manualmente en Preferencias del sistema, Colores y temas, Decoración de ventanas. Elige la paleta en Colores.

## Comportamiento

- La pestaña amarilla indica el foco. La pestaña inactiva se adapta al fondo de la ventana.
- Cerrar a la izquierda y maximizar o restaurar a la derecha. Los botones se ocultan si la aplicación no admite la acción. El menú de ventana de KWin proporciona las demás acciones, incluida minimizar. Esta versión usa posiciones fijas.
- Los títulos largos se abrevian en el centro. La pestaña ocupa todo el ancho al maximizar o si no se admite transparencia.
- El espacio transparente a la derecha forma parte del marco rectangular de KWin. Puede interceptar el ratón al redimensionar. Las aplicaciones que dibujan su propia cabecera pueden conservarla.
- La decoración no modifica el panel, el lanzador, el inicio de sesión ni los controles internos de cada aplicación.

Para limitar el ancho de las pestañas en píxeles lógicos, añade este grupo a `~/.config/berylliumrc` y vuelve a abrir las ventanas. El valor predeterminado es 460 y el intervalo admitido va de 160 a 1200.

```ini
[Decoration]
MaxTabWidth=380
```

## Recuperación

Antes de la primera activación se guardan el nombre del esquema y los valores de KWin que se modificarán en `$XDG_STATE_HOME/beryllium/appearance.json` (por defecto, `~/.local/state/beryllium/appearance.json`). Cambiar de variante conserva esa copia. La restauración la elimina al terminar y mantiene ambas paletas instaladas. Si no había un esquema explícito, se elige Breeze Light. No se guarda cada color personalizado de KDE.

En caso de que la decoración no se cargue, puedes volver a Breeze desde una consola de texto de tu usuario antes de volver a iniciar sesión.

```bash
kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key library org.kde.breeze
```

Para retirar el módulo, primero deja de usarlo, cierra sesión y elimina únicamente el archivo `org.minibota.beryllium.so` de la ruta que imprimió el instalador. Comprueba antes si otros usuarios del equipo lo utilizan.

## Desarrollo

En Debian 13 se necesitan build-essential, cmake, extra-cmake-modules, qt6-base-dev, qt6-qpa-plugins, libkf6coreaddons-dev y libkdecorations3-dev. Para ejecutar la compilación, las pruebas y generar la vista previa sin desplegar el módulo usa

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=/usr
cmake --build build --parallel 2
ctest --test-dir build --output-on-failure
python3 -B -m unittest discover -s tests -v
```

La imagen queda en `build/preview.png`. La prueba de renderizado comprueba escalas del 100, 125, 150, 175 y 200 por ciento y varios anchos. La de integración carga el módulo mediante KPluginFactory con un compositor simulado. Solo esa prueba depende de la API privada de KDecoration3. Se puede compilar únicamente el módulo con `-DBUILD_TESTING=OFF`.

Ver [recursos de Konsole y navegadores](LEEME.md).
