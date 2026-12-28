# Distribución de Beryllium en Plasma 6

Light y Dark comparten una sola distribución en la pantalla principal.

| Panel | Contenido | Altura de un panel nuevo |
| --- | --- | ---: |
| Superior | Workspaces, separador flexible y Pulse | 40 px |
| Inferior | Menú de aplicaciones Kickoff, tareas con título, separador de márgenes, bandeja del sistema y reloj de 24 horas | 54 px |

Las medidas son píxeles lógicos. Los paneles nuevos son opacos, de ancho completo y sin flotación. La plantilla usa los escritorios virtuales de la sesión. No configura sus nombres, no abre aplicaciones y no impone reglas de mosaico a las ventanas.

El gestor de tareas nuevo se limita al escritorio activo. Se configura en una sola fila, agrupa al faltar espacio y permite silenciar una aplicación. Los indicadores y contadores dependen de la integración de cada aplicación con Plasma. La bandeja mantiene los controles nativos, incluidos volumen y notificaciones.

## Instalar

Desde la carpeta del proyecto en tu sesión de Plasma 6, como usuario normal, puedes probar los paneles sin compilar ni cambiar el resto de la apariencia. Se necesita `gdbus`.

```sh
python3 install.py --dry-run --layout
python3 install.py --layout
```

La simulación describe el plan sin consultar el escritorio. El segundo comando instala ambos plasmoides y la plantilla y solicita el cambio a Plasma. Si Plasma todavía no reconoce los componentes, cierra sesión, vuelve a entrar y repite `python3 install.py --layout`.

Para activar también Light utiliza `python3 install.py --apply --layout`. Una instalación completa sin `--layout` copia los recursos y conserva la distribución. Cambiar entre Light y Dark con `--switch` también conserva los paneles.

### Qué sucede con los paneles que ya tengo

- Si los bordes superior e inferior están libres, se añaden ambos paneles.
- Si ya hay un panel inferior de Plasma con gestor de tareas (con etiquetas o de solo iconos) y bandeja del sistema, se conserva íntegro y solo se crea el superior. Se mantienen los lanzadores, tamaño, estilo y filtros del panel existente. Si ya tenías un paginador abajo también seguirá allí. Puedes retirarlo en el modo de edición de Plasma si prefieres tener los escritorios solo arriba.
- Si ya hay un panel arriba, varios abajo, un panel inferior incompatible o un panel de Beryllium, la instalación de paneles se detiene antes de hacer cambios. También se detiene si Plasma tiene bloqueada la edición o faltan componentes. El instalador conserva los paneles laterales y los de otras pantallas.
- Repetir `--layout` conserva la copia y evita la creación de duplicados.

**Actualización desde 0.7.0.** Si activaste el panel anterior con el instalador, usa primero `python3 install.py --restore-layout` y después `python3 install.py --layout`. La restauración es compatible con la copia de 0.7.0, incluso si se desplazó un panel anterior al borde superior con ocultación automática. Los paneles añadidos manualmente se gestionan desde el modo de edición de Plasma.

## Restaurar

`python3 install.py --restore-layout` retira solo los paneles creados por la instalación. La restauración general con `python3 install.py --restore` también lo hace si existe una copia pendiente. El panel inferior reutilizado permanece intacto. Los componentes siguen disponibles.

El instalador escribe `$XDG_STATE_HOME/beryllium/panels.json` (por defecto `~/.local/state/beryllium/panels.json`). Antes de crear los paneles guarda una marca aleatoria y la identidad del panel reutilizado, si lo hay. Al confirmar la creación anota el borde y los identificadores de cada panel nuevo y sus elementos. **Esta copia sirve para deshacer la instalación, no para reconstruir el escritorio ni los ajustes de sus elementos.**

Si has movido o bloqueado un panel nuevo, añadido o retirado elementos, o si se interrumpió la creación, comprueba los paneles antes de continuar. Cuando no puede verificar el conjunto, el instalador conserva la copia y se detiene. Guarda lo que necesites en otro panel y, si procede, retira manualmente el panel Beryllium modificado antes de repetir `--restore-layout`. Los ajustes personalizados de los elementos que retires con el panel también se perderán.

## Plantilla manual y tema global

**Modo de edición → Añadir panel → Paneles de Beryllium** aplica las mismas reglas de compatibilidad. La operación manual no genera copia del instalador. Se deshace desde el modo de edición.

**Precaución con Tema global → Distribución del escritorio.** Las dos variantes incluyen esta opción de KDE para perfiles nuevos. Al seleccionarla, Plasma puede eliminar la distribución anterior, incluidos los paneles y elementos del escritorio, antes de ejecutar el script del tema. La copia del instalador no permite recuperar esa operación. Para conservar tu escritorio, deja esa opción desmarcada y usa `--layout`. El instalador nunca solicita a Plasma que reinicialice la distribución.

## Referencias y pruebas

La implementación usa la [API de scripts de Plasma](https://develop.kde.org/docs/plasma/scripting/api/) y la [carga de plantillas de KDE](https://invent.kde.org/plasma/plasma-workspace/-/blob/Plasma/6.3/shell/scripting/scriptengine_v1.cpp). El comportamiento de la distribución global se puede comprobar en [ShellCorona::loadLookAndFeelDefaultLayout](https://invent.kde.org/plasma/plasma-workspace/-/blob/Plasma/6.3/shell/shellcorona.cpp#L680).

`python3 -m unittest discover -s tests -p test_panels.py` ejecuta la lógica de instalación y restauración en una sesión simulada con Node.js. Para comprobar que KDE reconoce la plantilla instalada, ejecuta `kpackagetool6 -t Plasma/LayoutTemplate -l` y busca `org.minibota.beryllium.panel`. Los dos plasmoides deben aparecer en `kpackagetool6 -t Plasma/Applet -l`.
