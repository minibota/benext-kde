# Beryllium Pulse

Pulse ocupa el extremo derecho del [panel superior](PANELS.md). Un clic, Espacio o Intro abre el detalle. El color del fondo y el contraste siguen el tema de Plasma.

- Las barras indican la carga instantánea de las CPU lógicas. Se muestran hasta ocho barras en el panel y veinticuatro en el detalle. En equipos con más hilos, cada barra representa la media de un grupo.
- El porcentaje mide la carga total de CPU. La temperatura es la máxima actual que publica el equipo. La memoria se expresa en unidades binarias, por ejemplo GiB.
- La cifra de disco del panel indica **espacio libre**. Si hay varias unidades, aparece la de menor porcentaje libre. Por debajo del 10 % se activa un aviso amarillo. El detalle muestra el espacio libre, ocupado y total de cada unidad en unidades decimales. Desplaza la lista para ver más de dos.
- Lectura y escritura indican la transferencia combinada de los discos en bytes por segundo, con prefijos decimales.

## Instalación y sensores

El [instalador de los paneles](PANELS.md#instalar) incluye el plasmoide. También puedes buscar «Beryllium Pulse» en **Añadir elementos gráficos** después de instalar el tema.

Se requieren Plasma 6, Kirigami, el módulo QML `org.kde.ksysguard.sensors` y el servicio local `ksystemstats`. En Debian 13 los dos últimos paquetes son `qml6-module-org-kde-ksysguard` y `ksystemstats`.

Pulse se suscribe a los sensores de KDE y actualiza la lista cuando se conectan o desconectan unidades. Las lecturas permanecen en memoria. Si un sensor no está disponible aparece `s/d`. Solo se muestran unidades con capacidad y espacio disponible válidos. KSystemStats puede identificar los volúmenes por etiqueta o identificador sin indicar su punto de montaje. Pulse evita deducir cuál contiene el sistema o si la unidad es SSD.

## Pruebas

Con `qmltestrunner` de Qt 6 en el PATH, puedes ejecutar ambas pruebas desde la raíz del repositorio.

```sh
tests/pulse/run.sh
tests/pulse/run.sh --sensors
```

La primera prueba utiliza muestras de CPU, RAM y disco y renderiza los controles en Light y Dark fuera de pantalla. La segunda carga también el módulo real de sensores y admite una sesión sin lecturas. Para comprobar los valores en vivo, compara Pulse con el Monitor del sistema de Plasma y conecta o desmonta una unidad extraíble.
