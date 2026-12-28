# Beryllium Workspaces

El extremo izquierdo del panel superior muestra los escritorios virtuales de KWin en su orden actual. La pestaña amarilla indica el escritorio activo. Puedes cambiar de escritorio con un clic o con el teclado al enfocar una pestaña. Los atajos de KWin siguen funcionando. El widget no modifica la distribución de ventanas.

## Personalización

- Para elegir los nombres y el orden, abre **Preferencias del sistema → Gestión de ventanas → Escritorios virtuales**. El widget lee los cambios de KWin. La instalación no crea ni renombra escritorios.
- Con el botón derecho sobre el widget, elige **Mostrar solo números** o **Mostrar números y nombres**. El widget guarda únicamente esta preferencia en la configuración de Plasma.
- Si falta espacio, las etiquetas se acortan y después pasan a números. Puedes consultar el nombre completo al pasar el puntero. Si tampoco caben los números, desplaza la fila con la rueda o arrástrala. Al cambiar de escritorio se muestra la pestaña activa.
- El botón **+** pide a KWin un escritorio nuevo al final de la lista, con el nombre predeterminado del sistema. Aparece si hay espacio, la sesión permite gestionar los escritorios y hay menos de veinte.
- Un punto rojo indica que una ventana de la actividad actual solicita atención en ese escritorio. Una ventana asignada a varios escritorios puede marcar varias pestañas. Se omiten las ventanas visibles en todos los escritorios. Las aplicaciones deciden cuándo solicitar atención, por lo que un mensaje sin leer no siempre genera un punto.

Los nombres permanecen en la sesión local y pueden aparecer en el panel o en las ayudas emergentes. Para compartir una captura sin esos nombres, usa el modo numérico y retira el puntero de las pestañas. El widget no registra títulos de ventanas ni exporta nombres.

## Integración con Plasma 6

Requiere Qt Quick, Qt Quick Controls, Kirigami y los módulos QML de Plasma 6, incluidos `org.kde.taskmanager`, `org.kde.config` y `org.kde.plasma.workspace.dbus`. No necesita servicios externos. La vista usa la paleta del sistema en Light y Dark.

El estado procede de [VirtualDesktopInfo](https://invent.kde.org/plasma/plasma-workspace/-/blob/Plasma/6.3/libtaskmanager/virtualdesktopinfo.h) y del modelo de tareas de Plasma. El cambio usa [setCurrentDesktop](https://invent.kde.org/plasma/kwin/-/blob/Plasma/6.3/src/org.kde.KWin.xml) con numeración desde uno. El alta usa [createDesktop](https://invent.kde.org/plasma/kwin/-/blob/Plasma/6.3/src/org.kde.KWin.VirtualDesktopManager.xml) con la posición de inserción desde cero. El estado visible sigue siempre la respuesta de Plasma.

## Pruebas

Ejecuta desde la raíz con Qt 6 y Kirigami disponibles.

```sh
QT_QPA_PLATFORM=offscreen QT_QUICK_BACKEND=software qmltestrunner -input tests/workspaces
```

Las pruebas usan datos ficticios y no llaman a KWin. Para comprobar la integración en una sesión de Plasma, alterna escritorios mediante una pestaña y un atajo del sistema, comprueba los avisos al cambiar de actividad y reduce el espacio del panel. Para probar **+**, usa una sesión de prueba en la que puedas crear un escritorio real.
