# Panel Beryllium en Plasma 6

Light y Dark comparten un panel inferior opaco de 54 píxeles lógicos, de ancho completo y sin flotación. De izquierda a derecha verás el botón **Menú** de Kickoff, las tareas con icono y título, un separador de márgenes, la bandeja del sistema y la hora en formato de 24 horas. Para añadir «Mostrar el escritorio» puedes usar el modo de edición de Plasma.

El gestor de tareas de KDE ocupa una fila y agrupa ventanas cuando falta espacio. Mantiene los avisos de atención y el control de silencio por aplicación. El contador de mensajes depende de la aplicación o del navegador y de su integración con Plasma. La bandeja conserva los controles nativos de notificaciones, salida de audio y micrófono si están disponibles en tu instalación. Los lanzadores anclados al panel anterior siguen allí.

## Probar y deshacer

Ejecuta estos comandos desde el repositorio en tu sesión de Plasma 6, sin `sudo`. Para cambiar los paneles hace falta `gdbus`. Puedes instalar la distribución por separado, sin compilar ni cambiar la apariencia.

```sh
python3 install.py --layout --dry-run
python3 install.py --layout
```

La simulación describe la operación sin consultar ni modificar la sesión. En la instalación completa, `python3 install.py --apply --layout` activa Light y añade el panel. Omitir `--layout` instala la plantilla y conserva tu distribución. Cambiar entre Light y Dark con `--switch` tampoco crea paneles.

- Si el borde inferior de la pantalla principal está libre, Beryllium lo ocupa.
- Si ya hay un panel inferior estándar y el borde superior está libre, el anterior pasa arriba con ocultación automática. Acerca el puntero al borde superior para acceder a sus elementos. Ambos paneles siguen activos.
- Si ambos bordes horizontales están ocupados, hay varios paneles inferiores o el panel que habría que mover está bloqueado, el instalador se detiene antes de cambiar los paneles. Tampoco mueve los laterales, los de otras pantallas ni los elementos del escritorio.
- Repetir `--layout` conserva la primera copia y evita duplicados.

Para recuperar solo los paneles usa `python3 install.py --restore-layout`. La restauración general con `python3 install.py --restore` también lo hace si existe una copia pendiente.

El instalador guarda `$XDG_STATE_HOME/beryllium/panels.json` (por defecto `~/.local/state/beryllium/panels.json`). Antes de cualquier cambio registra la identidad y visibilidad del panel inferior que va a mover, si lo hay, y una marca aleatoria para identificar el panel nuevo. Tras crearlo guarda su identificador y los de sus elementos. **La copia contiene únicamente los datos necesarios para deshacer esta operación.** Los ajustes y elementos del panel original siguen en Plasma.

Al restaurar se retira el panel creado por el instalador, incluidas las preferencias que hayas cambiado en él. Si lo has movido o le has añadido o quitado elementos, el instalador se detiene. Conserva lo que necesites en otro panel y, si procede, retira manualmente el panel Beryllium en el modo de edición antes de repetir `--restore-layout`. Si se interrumpió la creación, comprueba los paneles existentes antes de restaurar. La copia permanece hasta que Plasma confirma la operación.

## Otras formas de añadir el panel

**Modo de edición → Añadir panel → Panel Beryllium** usa un borde horizontal libre de la pantalla principal y da prioridad al inferior. No mueve los paneles anteriores. Esta opción manual se deshace desde el mismo modo de edición.

**Precaución con Tema global → Distribución del escritorio.** Las dos variantes incluyen esta opción de KDE para perfiles nuevos. Al seleccionarla, Plasma puede eliminar la distribución anterior, incluidos los paneles y elementos del escritorio, antes de ejecutar el script del tema. La copia del instalador no permite recuperar esa operación. Para conservar tu escritorio, deja esa opción desmarcada y usa `--layout`. El instalador nunca solicita a Plasma que reinicialice la distribución.

## Referencias y pruebas

La implementación usa la [API de scripts de Plasma](https://develop.kde.org/docs/plasma/scripting/api/) y la [carga de plantillas de KDE](https://invent.kde.org/plasma/plasma-workspace/-/blob/Plasma/6.3/shell/scripting/scriptengine_v1.cpp). El comportamiento de la distribución global se puede comprobar en [ShellCorona::loadLookAndFeelDefaultLayout](https://invent.kde.org/plasma/plasma-workspace/-/blob/Plasma/6.3/shell/shellcorona.cpp#L680).

`python3 -m unittest discover -s tests -p test_panels.py` ejecuta la lógica de instalación y restauración en una sesión simulada con Node.js. Para comprobar que KDE reconoce la plantilla instalada, ejecuta `kpackagetool6 -t Plasma/LayoutTemplate -l` y busca `org.minibota.beryllium.panel`.
